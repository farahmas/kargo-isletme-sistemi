export const getAdminSummary = async () => {
  const res = await fetch(
    "http://127.0.0.1:8000/api/planning/admin/summary/",
    {
      headers: {
        Authorization: `Bearer ${localStorage.getItem("accessToken")}`,
      },
    }
  );

  if (!res.ok) {
    throw new Error("Admin summary alınamadı");
  }

  return res.json();
};


