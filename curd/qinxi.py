import re
import os


def clean_mysql_to_postgres(input_path, output_path):
    print("开始执行高级结构化清洗（MySQL -> PostgreSQL）...")

    if not os.path.exists(input_path):
        print(f"错误：找不到源文件，请检查路径：{input_path}")
        return

    with open(input_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    lines = sql_content.split('\n')
    output = []

    in_table = False
    table_name = ""
    table_lines = []

    for line in lines:
        stripped = line.strip()

        if not in_table:
            # 1. 过滤掉 MySQL 独有的无用系统命令
            if stripped.upper().startswith('USE ') or stripped.upper().startswith('SET '):
                continue

            # 2. 处理创建数据库语句
            if stripped.upper().startswith('CREATE DATABASE'):
                db_name_match = re.search(r'CREATE\s+DATABASE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?', line,
                                          re.IGNORECASE)
                if db_name_match:
                    output.append(f"CREATE DATABASE {db_name_match.group(1)};\n")
                continue

            # 3. 识别建表语句的开始
            if stripped.upper().startswith('CREATE TABLE'):
                in_table = True
                tb_match = re.search(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?', line, re.IGNORECASE)
                raw_tb_name = tb_match.group(1)
                # 特殊处理：Postgres 里的 user 是保留字，必须加双引号
                table_name = f'"{raw_tb_name}"' if raw_tb_name == 'user' else raw_tb_name
                table_lines = []
                output.append(f"CREATE TABLE IF NOT EXISTS {table_name} (\n")
                continue

            # 4. 处理数据插入语句（只清洗结构层面的反引号，不破坏文章正文内容）
            if 'INSERT INTO' in line.upper():
                line = line.replace('`user`', '"user"').replace('`', '')

            output.append(line + '\n')

        else:
            # 5. 识别建表语句的结束 (MySQL 的 ENGINE 声明行)
            if stripped.startswith(')') or stripped.endswith(');') or 'ENGINE=' in stripped.upper():
                in_table = False
                processed_lines = []
                standalone_indexes = []

                for t_line in table_lines:
                    if not t_line.strip():
                        continue

                    # 替换包裹表名和字段名的反引号，特殊处理关键字 user
                    t_cleaned = t_line.replace('`user`', '"user"').replace('`', '')

                    # 移除列注释 COMMENT（Postgres 需单独声明，在此处直接移除以防报错）
                    t_cleaned = re.sub(r"COMMENT\s+'[^']*'", "", t_cleaned, flags=re.IGNORECASE)

                    # 将 MySQL 的内联 ENUM 转换为 PostgreSQL 通用的 VARCHAR(50)
                    t_cleaned = re.sub(r"ENUM\([^)]+\)", "VARCHAR(50)", t_cleaned, flags=re.IGNORECASE)

                    # 将自增主键转换为 PostgreSQL 标准的 SERIAL
                    t_cleaned = re.sub(r"INT\s+UNSIGNED\s+NOT\s+NULL\s+AUTO_INCREMENT", "SERIAL", t_cleaned,
                                       flags=re.IGNORECASE)
                    t_cleaned = re.sub(r"INT\s+NOT\s+NULL\s+AUTO_INCREMENT", "SERIAL", t_cleaned, flags=re.IGNORECASE)
                    t_cleaned = re.sub(r"INT\s+UNSIGNED\s+AUTO_INCREMENT", "SERIAL", t_cleaned, flags=re.IGNORECASE)
                    t_cleaned = re.sub(r"INT\s+AUTO_INCREMENT", "SERIAL", t_cleaned, flags=re.IGNORECASE)

                    # 移除无符号整型声明 UNSIGNED (Postgres不支持)
                    t_cleaned = re.sub(r"\bINT\s+UNSIGNED\b", "INT", t_cleaned, flags=re.IGNORECASE)

                    # 移除 PostgreSQL 无法直接识别的 ON UPDATE CURRENT_TIMESTAMP
                    t_cleaned = re.sub(r"ON\s+UPDATE\s+CURRENT_TIMESTAMP", "", t_cleaned, flags=re.IGNORECASE)

                    # 【核心修复】：利用正则提取内联索引，将其转化为 Postgres 标准的外置独立语句
                    unique_idx_match = re.match(r"^\s*UNIQUE\s+INDEX\s+(\w+)\s*\(([^)]+)\),?.*$", t_cleaned,
                                                re.IGNORECASE)
                    idx_match = re.match(r"^\s*INDEX\s+(\w+)\s*\(([^)]+)\),?.*$", t_cleaned, re.IGNORECASE)

                    if unique_idx_match:
                        idx_name = unique_idx_match.group(1)
                        idx_cols = unique_idx_match.group(2)
                        standalone_indexes.append(f"CREATE UNIQUE INDEX {idx_name} ON {table_name} ({idx_cols});")
                        continue  # 提取后跳过，不保留在建表语句内
                    elif idx_match:
                        idx_name = idx_match.group(1)
                        idx_cols = idx_match.group(2)
                        standalone_indexes.append(f"CREATE INDEX {idx_name} ON {table_name} ({idx_cols});")
                        continue  # 提取后跳过，不保留在建表语句内

                    processed_lines.append(t_cleaned)

                # 【核心修复】：由于移除了末尾的索引行，需动态修复建表内最后一个有效字段行末尾的逗号语法错误
                if processed_lines:
                    last_idx = len(processed_lines) - 1
                    while last_idx >= 0 and not processed_lines[last_idx].strip():
                        last_idx -= 1

                    if last_idx >= 0:
                        line_to_fix = processed_lines[last_idx].rstrip()
                        if line_to_fix.endswith(','):
                            processed_lines[last_idx] = line_to_fix[:-1] + '\n'

                # 写入清洗后的标准建表字段
                for p_line in processed_lines:
                    output.append(p_line)

                # 完美闭合表格
                output.append(");\n")

                # 在表外部追加刚刚提取出来的独立索引创建语句
                for index_stmt in standalone_indexes:
                    output.append(index_stmt + "\n")
                continue

            # 收集建表体内的行
            table_lines.append(line)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("".join(output))

    print(f"清洗成功！已成功生成完美的 PostgreSQL 脚本：\n{output_path}")


if __name__ == '__main__':
    # 你的原始 MySQL 文件路径
    source_file = r"D:\桌面\java\项目物料\02-数据库sql文件\database.sql"

    # 准备生成的新文件路径
    target_file = r"D:\桌面\java\项目物料\02-数据库sql文件\database_postgres2.sql"

    clean_mysql_to_postgres(source_file, target_file)