import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";

export default function ArticlePage() {
  const { id } = useParams();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchArticle = async () => {
      try {
        const res = await fetch(`http://localhost:5000/api/articles/${id}`);
        const data = await res.json();
        setArticle(data);
      } catch (err) {
        console.error("Failed to fetch article:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchArticle();
  }, [id]);

  if (loading) return <div className="article-page"><div className="loading-spinner">Loading article...</div></div>;
  if (!article) return <div className="article-page"><div className="state-message">Article not found.</div></div>;

  const dateStr = article.published_date
    ? new Date(article.published_date).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" })
    : new Date(article.created_at).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });

  return (
    <article className="article-page">
      {/* Category Label */}
      {article.category && (
        <Link
          to={`/category/${article.category.toLowerCase()}`}
          className="article-category-label"
        >
          {article.category}
        </Link>
      )}

      {/* Title */}
      <h1 className="article-title">{article.rewritten_title}</h1>

      {/* Meta Row */}
      <div className="article-meta-row">
        <span>{dateStr}</span>
        {article.author && (
          <>
            <span className="separator">•</span>
            <span>{article.author}</span>
          </>
        )}
        {article.source && (
          <>
            <span className="separator">•</span>
            <span>{article.source}</span>
          </>
        )}
      </div>

      {/* Featured Image */}
      {article.image_url ? (
        <img src={article.image_url} alt={article.rewritten_title} className="article-image" />
      ) : (
        <div className="article-image-placeholder">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <rect x="3" y="3" width="18" height="18" rx="2" />
            <circle cx="8.5" cy="8.5" r="1.5" />
            <path d="M21 15l-5-5L5 21" />
          </svg>
        </div>
      )}

      {/* Story Highlights */}
      {(article.story_highlights || article.summary) && (article.story_highlights || article.summary).length > 0 && (
        <div className="article-summary">
          <h3>Story Highlights</h3>
          <ul>
            {(article.story_highlights || article.summary).map((point, idx) => (
              <li key={idx}>{point}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Article Body with heading/table reconstruction */}
      <div className="article-body">
        {(() => {
          if (!article.rewritten_article) return null;

          const paragraphs = article.rewritten_article.split(/\n\n+/).filter(p => p.trim());
          const headings = article.headings || [];
          const tables = article.tables || [];
          const origCount = article.original_paragraphs_count || 1;
          const newCount = paragraphs.length;

          // Map original position to proportional position in rewritten text.
          // Headings go BEFORE the target paragraph (they introduce the section).
          const getTargetIdx = (after_idx) => {
            const raw = Math.round(after_idx * (newCount / Math.max(origCount, 1)));
            return Math.min(raw, newCount - 1);
          };

          // Build a map: paragraph index -> items to insert BEFORE that paragraph
          const insertsBefore = {};
          const usedIndices = new Set();

          headings.forEach((h, i) => {
            let tIdx = getTargetIdx(h.after_paragraph || 0);
            // Simple collision avoidance: shift down by 1 if already taken
            while (usedIndices.has(`h-${tIdx}`) && tIdx < newCount - 1) {
              tIdx++;
            }
            usedIndices.add(`h-${tIdx}`);
            if (!insertsBefore[tIdx]) insertsBefore[tIdx] = [];
            insertsBefore[tIdx].push({ type: 'heading', data: h, key: `h-${i}` });
          });

          tables.forEach((t, i) => {
            let tIdx = getTargetIdx(t.after_paragraph || 0);
            while (usedIndices.has(`t-${tIdx}`) && tIdx < newCount - 1) {
              tIdx++;
            }
            usedIndices.add(`t-${tIdx}`);
            if (!insertsBefore[tIdx]) insertsBefore[tIdx] = [];
            insertsBefore[tIdx].push({ type: 'table', data: t, key: `t-${i}` });
          });

          const renderTable = (t, key) => (
            <div key={key} className="table-responsive">
              <table className="esports-table">
                <thead>
                  <tr>
                    {t.headers.map((header, hIdx) => (
                      <th key={hIdx}>{header}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {t.rows.map((row, rIdx) => (
                    <tr key={rIdx}>
                      {row.map((cell, cIdx) => (
                        <td key={cIdx}>{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );

          return paragraphs.map((p, idx) => {
            const content = [];

            // Insert headings/tables BEFORE this paragraph
            if (insertsBefore[idx]) {
              insertsBefore[idx].forEach(item => {
                if (item.type === 'heading') {
                  const h = item.data;
                  if (h.level === "h2") {
                    content.push(<h2 key={item.key} className="article-inline-h2">{h.text}</h2>);
                  } else {
                    content.push(<h3 key={item.key} className="article-inline-h3">{h.text}</h3>);
                  }
                } else if (item.type === 'table') {
                  content.push(renderTable(item.data, item.key));
                }
              });
            }

            content.push(<p key={`p-${idx}`}>{p}</p>);
            return content;
          });
        })()}
      </div>

      {/* Source Metadata */}
      <div className="article-footer-meta">
        {article.source && <p><strong>Source:</strong> {article.source}</p>}
        {article.author && <p><strong>Author:</strong> {article.author}</p>}
        <p><strong>Published:</strong> {dateStr}</p>
      </div>
    </article>
  );
}
