import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";

const CATEGORY_DESCRIPTIONS = {
  technology: "Latest technology news, innovations, and digital trends.",
  business: "Business, finance, markets, and economic developments.",
  sports: "Sports news, scores, and athletic achievements worldwide.",
  entertainment: "Entertainment, celebrity, music, film, and pop culture news.",
  science: "Scientific discoveries, research breakthroughs, and space exploration.",
  world: "International news, global affairs, and geopolitical developments."
};

function ArticleCard({ article }) {
  const dateStr = article.published_date
    ? new Date(article.published_date).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })
    : new Date(article.created_at).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });

  return (
    <Link to={`/article/${article._id}`} className="card">
      <div className="card-img-wrapper">
        {article.image_url ? (
          <img src={article.image_url} alt={article.rewritten_title} />
        ) : (
          <div className="card-img-placeholder">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <circle cx="8.5" cy="8.5" r="1.5" />
              <path d="M21 15l-5-5L5 21" />
            </svg>
          </div>
        )}
      </div>
      <div className="card-content">
        {article.category && <span className="card-category">{article.category}</span>}
        <h2 className="card-title">{article.rewritten_title}</h2>
        <p className="card-preview">
          {article.rewritten_article ? article.rewritten_article.substring(0, 140) + "..." : ""}
        </p>
        <span className="card-date">{dateStr}</span>
      </div>
    </Link>
  );
}

export default function CategoryPage({ searchQuery }) {
  const { categorySlug } = useParams();
  const [articles, setArticles] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);

  // Capitalize slug to match API category values (e.g. "technology" -> "Technology")
  const categoryName = categorySlug.charAt(0).toUpperCase() + categorySlug.slice(1);

  const fetchArticles = async (pageNum, search) => {
    setLoading(true);
    try {
      let url = `http://localhost:5000/api/articles?category=${encodeURIComponent(categoryName)}&page=${pageNum}&limit=12`;
      if (search) url += `&search=${encodeURIComponent(search)}`;

      const res = await fetch(url);
      const data = await res.json();

      if (data.articles) {
        setArticles(data.articles);
        setTotalPages(data.total_pages || 1);
      }
    } catch (err) {
      console.error("Failed to fetch articles:", err);
    } finally {
      setLoading(false);
    }
  };

  // Reset page when category or search changes
  useEffect(() => {
    setPage(1);
    fetchArticles(1, searchQuery);
  }, [categorySlug, searchQuery]);

  useEffect(() => {
    fetchArticles(page, searchQuery);
  }, [page]);

  const description = CATEGORY_DESCRIPTIONS[categorySlug] || "";

  if (loading && articles.length === 0) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h1>{categoryName}</h1>
          <p>{description}</p>
        </div>
        <div className="loading-spinner">Loading articles...</div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>{categoryName}</h1>
        <p>
          {searchQuery
            ? <>Results for "{searchQuery}" in {categoryName}</>
            : description
          }
        </p>
      </div>

      {articles.length === 0 ? (
        <div className="state-message">
          {searchQuery
            ? <>No results found for "{searchQuery}" in {categoryName}.<p>Try a different search term.</p></>
            : <>No {categoryName.toLowerCase()} articles available yet.</>
          }
        </div>
      ) : (
        <>
          <div className="articles-grid">
            {articles.map((article) => (
              <ArticleCard key={article._id} article={article} />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="pagination">
              <button
                disabled={page <= 1}
                onClick={() => setPage(p => p - 1)}
              >
                ← Previous
              </button>
              <span className="page-info">Page {page} of {totalPages}</span>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage(p => p + 1)}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
