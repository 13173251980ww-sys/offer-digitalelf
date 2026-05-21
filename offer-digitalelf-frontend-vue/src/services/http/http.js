import axios from "axios";
import Message from "@/components/common/message.js";

const createHttpClient = (baseURL) => {
  const instance = axios.create({
    baseURL,
    timeout: 10000,
    withCredentials: true,
  });

  instance.interceptors.request.use(
    (req) => {
      console.log("[请求拦截] 请求配置:", req);
      return req;
    },
    (err) => Promise.reject(err),
  );

  instance.interceptors.response.use(
    (res) => {
      const data = res.data;

      if (data.code !== "00000" && data.code !== 1) {
        Message.error(data.msg || data.message || "请求失败", 3000);
      }

      return data;
    },
    (err) => {
      const data = err.response?.data;

      if (err.response?.status === 401) {
        console.error("[响应拦截] 401:", err.message);
      } else {
        Message.error(data?.msg || err.message || "请求失败", 3000);
      }

      return Promise.reject(data || err);
    },
  );

  return {
    get(url, params = {}, success, fail, options = {}) {
      instance
        .get(url, { params, ...options })
        .then((res) => {
          if ((res.code === "00000" || res.code === 1) && success) success(res);
          else if (fail) fail(res);
        })
        .catch((error) => {
          if (fail) fail(error);
        });
    },

    post(url, data = {}, success, fail, options = {}) {
      instance
        .post(url, data, { ...options })
        .then((res) => {
          if ((res.code === "00000" || res.code === 1) && success) success(res);
          else if (fail) fail(res);
        })
        .catch((error) => {
          if (fail) fail(error);
        });
    },

    put(url, data = {}, success, fail, options = {}) {
      instance
        .put(url, data, { ...options })
        .then((res) => {
          if ((res.code === "00000" || res.code === 1) && success) success(res);
          else if (fail) fail(res);
        })
        .catch((error) => {
          if (fail) fail(error);
        });
    },

    delete(url, params = {}, success, fail, options = {}) {
      instance
        .delete(url, { params, ...options })
        .then((res) => {
          if ((res.code === "00000" || res.code === 1) && success) success(res);
          else if (fail) fail(res);
        })
        .catch((error) => {
          if (fail) fail(error);
        });
    },
  };
};

export const nodeHttp = createHttpClient(import.meta.env.VITE_NODE_API_BASE_URL);
export const pythonHttp = createHttpClient(import.meta.env.VITE_PYTHON_API_BASE_URL);
