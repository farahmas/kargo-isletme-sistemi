//frontend/src/services/routes.service.js


import apiClient from "./apiClient";

export const getPlanningRuns = async () => {
  const response = await apiClient.get("/planning/runs/");
  return response.data;
};

export const getRunVehicles = async (runId) => {
  const response = await apiClient.get(`/planning/runs/${runId}/vehicles/`);
  return response.data;
};


export const getVehicleRouteDetail = async (vehicleId) => {
  const response = await apiClient.get(
    `/planning/vehicles/${vehicleId}/detail/`
  );
  return response.data;
};

export const startPlanningRun = async () => {
  const response = await apiClient.post("/planning/run/");
  return response.data;
};


