import api from "./api";

export const uploadService = {
  // Upload a document with user_id in query params and multipart file body
  async upload(file, userId) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post("/api/upload/", formData, {
      params: { user_id: userId },
      headers: {
        "Content-Type": "multipart/form-data",
      },
      timeout: 120000,
    });
    return response.data;
  },
};

export default uploadService;
