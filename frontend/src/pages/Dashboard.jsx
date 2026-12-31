import { useNavigate } from "react-router-dom";
import "./Dashboard.css";
import { useState } from "react";

import Navbar from "../components/Navbar";
import ResearchForm from "../components/ResearchForm";
import ResearchResults from "../components/ResearchResults";
import LoadingSpinner from "../components/LoadingSpinner";

import api from "../services/api";

function Dashboard() {

  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);

  const [report, setReport] = useState("");

  const [sections, setSections] = useState([]);

  const [researchId, setResearchId] = useState(null);
  const [hero, setHero] = useState(null);

  const startResearch = async (topic, file) => {

    if (!topic) {
      alert("Please enter a research topic");
      return;
    }

    try {

      setLoading(true);

      const formData = new FormData();

      formData.append("topic", topic);

      if (file) {
        formData.append("file", file);
      }

      const response = await api.post(
        "/research",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setReport(response.data.report);
      setHero(response.data.hero);

      setSections(response.data.sections || []);

      setResearchId(response.data.research_id);

    } catch (error) {

      console.error(error);

      const status = error.response?.status;

      if (status === 401) {

        localStorage.removeItem("token");
        localStorage.removeItem("username");

        alert("Your session is no longer valid. Please register or log in again.");

        navigate("/login");

      } else {

        const detail = error.response?.data?.detail;

        alert(
          `Research Failed (${status || "no response from server"})` +
          (typeof detail === "string" ? `: ${detail}` : "")
        );

      }

    } finally {

      setLoading(false);

    }

  };

  return (

    <>

      <Navbar />

      {loading && <LoadingSpinner />}

      <div className="dashboard">

        <div className="pageHeader">

          <div>

            <h1>Research Workspace</h1>

            <p>
              Generate AI-powered research reports and presentations.
            </p>

          </div>

        </div>

        <div className="workspace">

          <div className="leftPanel">

            <div className="card">

              <div className="cardTitle">

                📂 Research Input

              </div>

              <ResearchForm onStart={startResearch} />

            </div>

            <div className="card statusCard">

              <div className="cardTitle">

                🤖 AI Status

              </div>

              <div className="statusItem">

                {loading
                  ? "🟣 Research in Progress..."
                  : "🟢 Waiting for Input"}

              </div>

              <div className="statusText">

                {loading
                  ? "The AI is planning, analyzing documents, and generating your research report."
                  : "Enter a research topic and click Start Research."}

              </div>

            </div>

            <div className="card tipsCard">

              <div className="cardTitle">

                💡 Tips

              </div>

              <ul>

                <li>Use specific research topics.</li>

                <li>Upload supporting PDF documents.</li>

                <li>Wait for the AI workflow to complete.</li>

                <li>Download the generated DOCX and PPT.</li>

              </ul>

            </div>

          </div>

          <div className="rightPanel">

            <div className="reportHeader">

              <h2>📄 Report Preview</h2>

            </div>

            <ResearchResults
              report={report}
              hero={hero}
              sections={sections}
              researchId={researchId}
            />

          </div>

        </div>

      </div>

    </>

  );

}

export default Dashboard;
