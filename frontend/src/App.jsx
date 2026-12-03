import { BrowserRouter as Router, Routes, Route, NavLink, useNavigate, useLocation } from "react-router-dom";
import { useState, useCallback, useEffect } from "react";
import HomePage from "./pages/HomePage";
import CategoryPage from "./pages/CategoryPage";
import ArticlePage from "./pages/ArticlePage";

const CATEGORIES = ["Technology", "Business", "Sports", "Entertainment", "Science", "World"];

function SearchIcon() {
  return (
    <svg className="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8" />
      <line x1="21" y1="21" x2="16.65" y2="16.65" />
    </svg>
  );
}

function MoonIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
    </svg>
  );
}

function SunIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="5"></circle>
      <line x1="12" y1="1" x2="12" y2="3"></line>
      <line x1="12" y1="21" x2="12" y2="23"></line>
      <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
      <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
      <line x1="1" y1="12" x2="3" y2="12"></line>
      <line x1="21" y1="12" x2="23" y2="12"></line>
      <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
      <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
    </svg>
  );
}

function Header({ onSearch, isDark, toggleTheme }) {
  const [query, setQuery] = useState("");
  const navigate = useNavigate();
  const location = useLocation();

  const handleSubmit = (e) => {
    e.preventDefault();
    onSearch(query.trim());
  };

  const handleChange = (e) => {
    const val = e.target.value;
    setQuery(val);
    onSearch(val.trim());
  };

  // Determine active category from route
  const pathParts = location.pathname.split("/");
  const activeCategory = pathParts[1] === "category" ? pathParts[2] : null;

  return (
    <header className="site-header">
      <div className="header-top">
        <NavLink to="/" className="site-logo" onClick={() => { setQuery(""); onSearch(""); }}>
          NEWS<span>INTEL</span>
        </NavLink>
        <div className="search-box">
          <form className="search-input-wrapper" onSubmit={handleSubmit}>
            <SearchIcon />
            <input
              type="text"
              placeholder="Search articles..."
              value={query}
              onChange={handleChange}
            />
          </form>
          <button className="theme-toggle" onClick={toggleTheme} aria-label="Toggle Theme">
            {isDark ? <SunIcon /> : <MoonIcon />}
          </button>
        </div>
      </div>
      <nav className="category-nav">
        <div className="category-nav-inner">
          <NavLink
            to="/"
            end
            className={!activeCategory ? "active" : ""}
          >
            All
          </NavLink>
          {CATEGORIES.map(cat => (
            <NavLink
              key={cat}
              to={`/category/${cat.toLowerCase()}`}
              className={activeCategory === cat.toLowerCase() ? "active" : ""}
              onClick={() => { setQuery(""); onSearch(""); }}
            >
              {cat}
            </NavLink>
          ))}
        </div>
      </nav>
    </header>
  );
}

function AppContent() {
  const [searchQuery, setSearchQuery] = useState("");
  const [isDark, setIsDark] = useState(() => {
    const saved = localStorage.getItem("newsintel_theme");
    return saved ? saved === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
  });

  useEffect(() => {
    if (isDark) {
      document.body.classList.add("dark");
      localStorage.setItem("newsintel_theme", "dark");
    } else {
      document.body.classList.remove("dark");
      localStorage.setItem("newsintel_theme", "light");
    }
  }, [isDark]);

  const toggleTheme = () => setIsDark(!isDark);

  const handleSearch = useCallback((q) => {
    setSearchQuery(q);
  }, []);

  return (
    <>
      <Header onSearch={handleSearch} isDark={isDark} toggleTheme={toggleTheme} />
      <Routes>
        <Route path="/" element={<HomePage searchQuery={searchQuery} />} />
        <Route path="/category/:categorySlug" element={<CategoryPage searchQuery={searchQuery} />} />
        <Route path="/article/:id" element={<ArticlePage />} />
      </Routes>
    </>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
