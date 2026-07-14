/**
 * 前端运行时配置。
 * Vite 只会向客户端暴露以 VITE_ 开头的环境变量；不要在此文件中写入真实密钥。
 */
export const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
}

export const aiChatConfig = {
  apiEndpoint: import.meta.env.VITE_DASHSCOPE_API_ENDPOINT
    || 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
  apiKey: import.meta.env.VITE_DASHSCOPE_API_KEY || '',
  model: import.meta.env.VITE_DASHSCOPE_MODEL || 'qwen3-max-preview',
}
