
import sqlite3
import os
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)

app = Flask(__name__)
app.secret_key = "book-library-secret"

DB_NAME = os.path.join(app.root_path, "books.db")


# Koneksi database
def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# Membuat tabel database
def init_db():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul VARCHAR(100) NOT NULL,
            penulis VARCHAR(100) NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Menampilkan daftar buku dan pencarian
@app.route("/")
def index():
    keyword = request.args.get("q", "").strip()

    conn = connect_db()

    books = conn.execute("""
        SELECT * FROM books
        WHERE judul LIKE ? OR penulis LIKE ?
        ORDER BY id DESC
    """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        books=books,
        total=total,
        keyword=keyword
    )


# Menambahkan buku
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        judul = request.form["judul"].strip()
        penulis = request.form["penulis"].strip()

        if not judul or not penulis:
            flash("Semua data wajib diisi!", "error")
            return render_template("add.html")

        conn = connect_db()

        conn.execute(
            "INSERT INTO books (judul, penulis) VALUES (?, ?)",
            (judul, penulis)
        )

        conn.commit()
        conn.close()

        flash("Buku berhasil ditambahkan!", "success")
        return redirect(url_for("index"))

    return render_template("add.html")


# Mengedit buku
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = connect_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (id,)
    ).fetchone()

    if book is None:
        conn.close()
        return "Buku tidak ditemukan", 404

    if request.method == "POST":
        judul = request.form["judul"].strip()
        penulis = request.form["penulis"].strip()

        if not judul or not penulis:
            flash("Semua data wajib diisi!", "error")
            conn.close()
            return render_template("edit.html", book=book)

        conn.execute("""
            UPDATE books
            SET judul = ?, penulis = ?
            WHERE id = ?
        """, (judul, penulis, id))

        conn.commit()
        conn.close()

        flash("Data buku berhasil diperbarui!", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template("edit.html", book=book)


# Menghapus buku
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = connect_db()

    conn.execute(
        "DELETE FROM books WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    flash("Buku berhasil dihapus!", "success")
    return redirect(url_for("index"))


# Menjalankan aplikasi
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=6001, debug=True)
