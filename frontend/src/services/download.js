import api from "./api";

// Fetches through Axios so the JWT and VITE_API_URL are applied
export const downloadFile = async (researchId, kind) => {
  try {
    const response = await api.get(`/download/${researchId}/${kind}`, {
      responseType: "blob",
    });

    const extension = kind === "report" ? "docx" : "pptx";
    const url = URL.createObjectURL(response.data);
    const link = document.createElement("a");

    link.href = url;
    link.download = `research_${researchId}.${extension}`;
    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) {
    console.error(error);
    alert("Download failed. Please log in again or regenerate the report.");
  }
};
