from flask import Flask, render_template, request, redirect, send_file
import mysql.connector
from fpdf import FPDF

app = Flask(__name__)

# ================= DATABASE =================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="db_rawat_inap_ahmad"
)

def get_cursor():
    return db.cursor(dictionary=True)

# ================= INDEX =================
@app.route("/")
def index():
    cursor = get_cursor()
    cursor.execute("""
        SELECT 
            t.id_transaksi_ahmad,
            p.nama_ahmad,
            k.status_kamar_ahmad AS status_kamar,
            r.tgl_masuk_ahmad,
            r.tgl_keluar_ahmad,
            t.total_biaya_ahmad,
            t.status_pembayaran_ahmad
        FROM transaksi_ahmad t
        JOIN pasien_ahmad p ON t.id_pasien_ahmad = p.id_pasien_ahmad
        LEFT JOIN rawat_inap_ahmad r ON t.id_rawat_ahmad = r.id_rawat_ahmad
        LEFT JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
    """)
    data = cursor.fetchall()
    return render_template("index_ahmad.html", data=data)

# ================= TAMBAH =================
@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    cursor = get_cursor()

    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    pasien = cursor.fetchall()

    cursor.execute("""
        SELECT 
            r.id_rawat_ahmad,
            k.no_kamar_ahmad,
            k.kelas_ahmad,
            k.status_kamar_ahmad
        FROM rawat_inap_ahmad r
        JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
    """)
    rawat_inap = cursor.fetchall()

    if request.method == "POST":
        cursor.execute("""
            INSERT INTO transaksi_ahmad
            (id_pasien_ahmad, id_rawat_ahmad, total_biaya_ahmad, status_pembayaran_ahmad, tgl_ahmad)
            VALUES (%s, %s, %s, %s, CURDATE())
        """, (
            request.form["pasien"],
            request.form["rawat_inap"],
            request.form["total"],
            request.form["status"]
        ))
        db.commit()
        return redirect("/")

    return render_template("form_ahmad.html", pasien=pasien, rawat_inap=rawat_inap)

# ================= EDIT =================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    cursor = get_cursor()

    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    pasien = cursor.fetchall()

    cursor.execute("""
        SELECT 
            r.id_rawat_ahmad,
            k.no_kamar_ahmad,
            k.kelas_ahmad,
            k.status_kamar_ahmad
        FROM rawat_inap_ahmad r
        JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
    """)
    rawat_inap = cursor.fetchall()

    if request.method == "POST":
        cursor.execute("""
            UPDATE transaksi_ahmad SET
                id_pasien_ahmad=%s,
                id_rawat_ahmad=%s,
                total_biaya_ahmad=%s,
                status_pembayaran_ahmad=%s
            WHERE id_transaksi_ahmad=%s
        """, (
            request.form["pasien"],
            request.form["rawat_inap"],
            request.form["total"],
            request.form["status"],
            id
        ))
        db.commit()
        return redirect("/")

    cursor.execute("""
        SELECT 
            t.*,
            r.tgl_masuk_ahmad,
            r.tgl_keluar_ahmad,
            k.status_kamar_ahmad AS status_kamar,
            k.kelas_ahmad
        FROM transaksi_ahmad t
        JOIN rawat_inap_ahmad r ON t.id_rawat_ahmad = r.id_rawat_ahmad
        JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
        WHERE t.id_transaksi_ahmad=%s
    """, (id,))
    data = cursor.fetchone()

    return render_template(
        "update_ahmad.html",
        data=data,
        pasien=pasien,
        rawat_inap=rawat_inap
    )

# ================= HAPUS =================
@app.route("/hapus/<int:id>")
def hapus(id):
    cursor = get_cursor()
    cursor.execute("DELETE FROM transaksi_ahmad WHERE id_transaksi_ahmad=%s", (id,))
    db.commit()
    return redirect("/")

# ================= PASIEN =================
@app.route("/pasien")
def pasien():
    cursor = get_cursor()
    cursor.execute("SELECT * FROM pasien_ahmad")
    data = cursor.fetchall()
    return render_template("pasien_ahmad.html", pasien=data)

# ================= CETAK PASIEN =================
@app.route("/cetak_pasien")
def cetak_pasien():
    cursor = get_cursor()
    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    data = cursor.fetchall()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Laporan Data Pasien", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 12)
    for p in data:
        pdf.cell(0, 8, f"{p['id_pasien_ahmad']} - {p['nama_ahmad']}", ln=True)

    pdf.output("laporan_pasien.pdf")
    return send_file("laporan_pasien.pdf", as_attachment=True)

# ================= CETAK STRUK =================
@app.route("/cetak_struk/<int:id>")
def cetak_struk(id):
    cursor = get_cursor()
    cursor.execute("""
        SELECT 
            t.id_transaksi_ahmad,
            p.nama_ahmad,
            k.kelas_ahmad,
            r.tgl_masuk_ahmad,
            r.tgl_keluar_ahmad,
            t.total_biaya_ahmad,
            t.status_pembayaran_ahmad
        FROM transaksi_ahmad t
        JOIN pasien_ahmad p ON t.id_pasien_ahmad = p.id_pasien_ahmad
        JOIN rawat_inap_ahmad r ON t.id_rawat_ahmad = r.id_rawat_ahmad
        JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
        WHERE t.id_transaksi_ahmad=%s
    """, (id,))
    tr = cursor.fetchone()

    pdf = FPDF("P", "mm", (80, 150))
    pdf.add_page()
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "STRUK PEMBAYARAN", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 10)
    for k, v in tr.items():
        pdf.cell(35, 6, k.replace("_ahmad", "").replace("_", " ").title(), 0)
        pdf.cell(40, 6, f": {v}", 0, 1)

    pdf.output(f"struk_{id}.pdf")
    return send_file(f"struk_{id}.pdf", as_attachment=True)

@app.route("/cetak_transaksi")
def cetak_transaksi():
    cursor = get_cursor()
    cursor.execute("""
        SELECT 
            t.id_transaksi_ahmad,
            p.nama_ahmad,
            k.kelas_ahmad,
            r.tgl_masuk_ahmad,
            r.tgl_keluar_ahmad,
            t.total_biaya_ahmad,
            t.status_pembayaran_ahmad
        FROM transaksi_ahmad t
        JOIN pasien_ahmad p ON t.id_pasien_ahmad = p.id_pasien_ahmad
        LEFT JOIN rawat_inap_ahmad r ON t.id_rawat_ahmad = r.id_rawat_ahmad
        LEFT JOIN kamar_ahmad k ON r.id_kamar_ahmad = k.id_kamar_ahmad
    """)
    data = cursor.fetchall()

    pdf = FPDF("L", "mm", "A4")
    pdf.add_page()

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "LAPORAN TRANSAKSI RAWAT INAP", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "B", 10)
    headers = [
        "ID", "Pasien", "Kelas",
        "Masuk", "Keluar",
        "Total", "Status"
    ]
    widths = [15, 40, 25, 30, 30, 30, 30]

    for i in range(len(headers)):
        pdf.cell(widths[i], 8, headers[i], 1, 0, "C")
    pdf.ln()

    pdf.set_font("Arial", "", 10)
    for d in data:
        pdf.cell(15, 8, str(d["id_transaksi_ahmad"]), 1)
        pdf.cell(40, 8, d["nama_ahmad"], 1)
        pdf.cell(25, 8, str(d["kelas_ahmad"]), 1)
        pdf.cell(30, 8, str(d["tgl_masuk_ahmad"]), 1)
        pdf.cell(30, 8, str(d["tgl_keluar_ahmad"]), 1)
        pdf.cell(30, 8, f"Rp {int(d['total_biaya_ahmad']):,}", 1)
        pdf.cell(30, 8, d["status_pembayaran_ahmad"], 1)
        pdf.ln()

    pdf.output("laporan_transaksi.pdf")
    return send_file("laporan_transaksi.pdf", as_attachment=True)


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
