import { useState, useEffect } from "react";
import { Link } from "react-router-dom";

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

export default function HomePage({ searchQuery }) {
  const [articles, setArticles] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);

  const fetchArticles = async (pageNum, search) => {
    setLoading(true);
    try {
      let url = `http://localhost:5000/api/articles?page=${pageNum}&limit=13`;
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

  useEffect(() => {
    setPage(1);
    fetchArticles(1, searchQuery);
  }, [searchQuery]);

  useEffect(() => {
    fetchArticles(page, searchQuery);
  }, [page]);

  if (loading && articles.length === 0) {
    return (
      <div className="page-container">
        <div className="loading-spinner">Loading articles...</div>
      </div>
    );
  }

  if (!loading && articles.length === 0) {
    return (
      <div className="page-container">
        <div className="state-message">
          {searchQuery
            ? <>No results found for "{searchQuery}".<p>Try a different search term.</p></>
            : <>No articles available yet.<p>Articles will appear here once the pipeline processes them.</p></>
          }
        </div>
      </div>
    );
  }

  // Split: first article is featured, next 3 are sidebar, rest are grid
  const featured = articles[0];
  const sidebar = articles.slice(1, 4);
  const rest = articles.slice(4);

  return (
    <div className="page-container">
      {/* Featured Section */}
      {!searchQuery && page === 1 && (
        <div className="featured-section">
          <div className="featured-main">
            <ArticleCard article={featured} />
          </div>
          {sidebar.length > 0 && (
            <div className="featured-sidebar">
              {sidebar.map((a) => (
                <ArticleCard key={a._id} article={a} />
              ))}
            </div>
          )}
        </div>
      )}

      {/* Search indicator */}
      {searchQuery && (
        <div className="page-header">
          <h1>Search results</h1>
          <p>Showing results for "{searchQuery}"</p>
        </div>
      )}

      {/* Grid of remaining articles */}
      {(searchQuery || page > 1 ? articles : rest).length > 0 && (
        <>
          {!searchQuery && page === 1 && <div className="section-label">Latest News</div>}
          <div className="articles-grid">
            {(searchQuery || page > 1 ? articles : rest).map((article) => (
              <ArticleCard key={article._id} article={article} />
            ))}
          </div>
        </>
      )}

      {/* Pagination */}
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
    </div>
  );
}
