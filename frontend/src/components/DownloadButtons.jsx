import { downloadFile } from "../services/download";

function DownloadButtons({ researchId }) {
  return (
    <div className="downloadButtons">
      <button
        className={`downloadBtn reportBtn ${!researchId ? "disabledBtn" : ""}`}
        disabled={!researchId}
        onClick={() => downloadFile(researchId, "report")}
      >
        📄 Download Report
      </button>

      <button
        className={`downloadBtn pptBtn ${!researchId ? "disabledBtn" : ""}`}
        disabled={!researchId}
        onClick={() => downloadFile(researchId, "ppt")}
      >
        📊 Download Presentation
      </button>
    </div>
  );
}

export default DownloadButtons;
