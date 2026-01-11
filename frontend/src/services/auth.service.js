//frontend/src/services/auth.service.js

import apiClient from "./apiClient";

export const login = async (username, password) => {
  const response = await apiClient.post("/auth/token/", {
    username,
    password,
  });

  const { access, refresh } = response.data;

  localStorage.setItem("accessToken", access);
  localStorage.setItem("refreshToken", refresh);


  return response.data;
};



