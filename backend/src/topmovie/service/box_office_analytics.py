import pandas as pd

from topmovie.infra.database import engine


def load_top30_df() -> pd.DataFrame:
    """读取豆瓣 Top30 电影及其导演、出品公司关系数据。"""
    query = """
        SELECT
            m.id,
            m.title,
            m.rating,
            m.release_year,
            m.country,
            m.genre,
            m.budget,
            m.total_box_office,
            COALESCE(d.name, m.director) AS director_name,
            s.name AS studio_name
        FROM movies m
        LEFT JOIN directors d ON m.director_id = d.id
        LEFT JOIN studios s ON m.studio_id = s.id
        ORDER BY m.rating DESC, m.total_box_office DESC
    """
    return pd.read_sql(query, engine)


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["total_box_office"] = pd.to_numeric(df["total_box_office"], errors="coerce")
    df["budget"] = pd.to_numeric(df["budget"], errors="coerce")
    return df


def summary():
    df = _clean(load_top30_df())
    valid = df[df["total_box_office"].notna()]

    top_movie = None
    if not valid.empty:
        row = valid.sort_values("total_box_office", ascending=False).iloc[0]
        top_movie = {
            "title": row["title"],
            "total_box_office": float(row["total_box_office"]),
        }

    return {
        "total_movies": int(len(df)),
        "average_rating": round(float(df["rating"].mean()), 2),
        "total_box_office": round(float(valid["total_box_office"].sum()), 2),
        "average_box_office": round(float(valid["total_box_office"].mean()), 2),
        "top_box_office_movie": top_movie,
        "currency": "USD",
    }


def top(limit: int = 10, sort_by: str = "box_office"):
    df = _clean(load_top30_df())
    sort_map = {
        "box_office": ("total_box_office", False),
        "rating": ("rating", False),
        "year": ("release_year", False),
    }
    column, ascending = sort_map.get(sort_by, sort_map["box_office"])
    result = df.sort_values(column, ascending=ascending).head(limit)
    return result.fillna("").to_dict(orient="records")


def by_director():
    df = _clean(load_top30_df())
    grouped = (
        df.groupby("director_name")
        .agg(
            movie_count=("title", "count"),
            average_rating=("rating", "mean"),
            total_box_office=("total_box_office", "sum"),
        )
        .reset_index()
        .sort_values("total_box_office", ascending=False)
    )
    return grouped.to_dict(orient="records")


def by_genre():
    df = _clean(load_top30_df())
    expanded = (
        df.assign(genre=df["genre"].str.split("/"))
        .explode("genre")
        .copy()
    )
    expanded["genre"] = expanded["genre"].str.strip()
    grouped = (
        expanded.groupby("genre")
        .agg(
            movie_count=("title", "count"),
            average_rating=("rating", "mean"),
            total_box_office=("total_box_office", "sum"),
        )
        .reset_index()
        .sort_values("total_box_office", ascending=False)
    )
    return grouped.to_dict(orient="records")


def by_country():
    df = _clean(load_top30_df())
    expanded = (
        df.assign(country=df["country"].str.split("/"))
        .explode("country")
        .copy()
    )
    expanded["country"] = expanded["country"].str.strip()
    grouped = (
        expanded.groupby("country")
        .agg(
            movie_count=("title", "count"),
            average_rating=("rating", "mean"),
            total_box_office=("total_box_office", "sum"),
        )
        .reset_index()
        .sort_values("total_box_office", ascending=False)
    )
    return grouped.to_dict(orient="records")


def roi():
    df = _clean(load_top30_df())
    valid = df[df["budget"].notna() & df["total_box_office"].notna()].copy()
    valid["roi"] = (valid["total_box_office"] - valid["budget"]) / valid["budget"]
    valid = valid.sort_values("roi", ascending=False)
    return valid[
        ["title", "budget", "total_box_office", "roi"]
    ].to_dict(orient="records")


def export_csv():
    return load_top30_df().to_csv(index=False)
