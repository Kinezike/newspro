import axios, { AxiosError, type AxiosResponse } from "axios";

/** Axios instance configured for the SectorPulse API */
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api/v1",
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

/** Standard API error response shape */
interface ApiErrorResponse {
  detail: string;
  code?: string;
}

/** Response interceptor for unified error handling */
apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error: AxiosError<ApiErrorResponse>) => {
    if (error.response) {
      const status = error.response.status;
      const detail = error.response.data?.detail || "请求失败";

      switch (status) {
        case 401:
          console.error("[API] 未授权:", detail);
          break;
        case 403:
          console.error("[API] 禁止访问:", detail);
          break;
        case 404:
          console.error("[API] 资源未找到:", detail);
          break;
        case 422:
          console.error("[API] 参数验证失败:", detail);
          break;
        case 500:
          console.error("[API] 服务器内部错误:", detail);
          break;
        default:
          console.error(`[API] 请求错误 (${status}):`, detail);
      }
    } else if (error.request) {
      console.error("[API] 网络错误: 无法连接到服务器");
    } else {
      console.error("[API] 请求配置错误:", error.message);
    }

    return Promise.reject(error);
  }
);

export default apiClient;
