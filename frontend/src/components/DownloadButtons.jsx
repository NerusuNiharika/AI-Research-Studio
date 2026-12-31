import { useState } from "react";
import { downloadFile } from "../services/download";

function DownloadButtons({ researchId }) {
  // Which file is being fetched: "report", "ppt" or null
  const [busy, setBusy] = useState(null);

  const handleDownload = async (kind) => {
    setBusy(kind);

    try {
      await downloadFile(researchId, kind);
    } finally {
      setBusy(null);
    }
  };

  const disabled = !researchId || busy !== null;

  return (
    <div className="downloadButtons">
      <button
        className={`downloadBtn reportBtn ${disabled ? "disabledBtn" : ""}`}
        disabled={disabled}
        onClick={() => handleDownload("report")}
      >
        {busy === "report" ? "⏳ Downloading Report..." : "📄 Download Report"}
      </button>

      <button
        className={`downloadBtn pptBtn ${disabled ? "disabledBtn" : ""}`}
        disabled={disabled}
        onClick={() => handleDownload("ppt")}
      >
        {busy === "ppt" ? "⏳ Downloading Presentation..." : "📊 Download Presentation"}
      </button>
    </div>
  );
}

export default DownloadButtons;
