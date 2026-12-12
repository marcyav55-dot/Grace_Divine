import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../services/api";

export default function ArticleDetail() {
  const { slug } = useParams();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    api.getArticleBySlug(slug)
      .then((data) => { if (active) setArticle(data); })
      .catch((err) => { if (active) setError(err.message || "Article introuvable."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [slug]);

  const imageUrl = article?.image
    ? (article.image.startsWith("http") ? article.image : `${api.baseUrl}${article.image}`)
    : null;

  return (
    <main style={{ marginTop: 110, minHeight: "60vh", padding: "48px 24px", background: "var(--bg-light)" }}>
      <article style={{ maxWidth: 850, margin: "0 auto", background: "var(--bg-white)", padding: 28, borderRadius: 14 }}>
        <Link to="/blog">← Retour au blog</Link>
        {loading ? <p>Chargement de l'article...</p> : error ? <p role="alert">{error}</p> : article ? (
          <>
            <h1>{article.title}</h1>
            <p style={{ color: "var(--text-secondary)" }}>{article.author} · {article.published_at ? new Date(article.published_at).toLocaleDateString("fr-FR") : ""}</p>
            {imageUrl && <img src={imageUrl} alt={article.title} style={{ width: "100%", maxHeight: 420, objectFit: "cover", borderRadius: 10 }} />}
            {article.excerpt && <p style={{ fontWeight: 600 }}>{article.excerpt}</p>}
            <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.8 }}>{article.content}</div>
          </>
        ) : <p>Article introuvable.</p>}
      </article>
    </main>
  );
}
