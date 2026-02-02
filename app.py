from flask import Flask, render_template, request, redirect, send_file
import mysql.connector
from fpdf import FPDF
import os
app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="db_rawat_inap_anggi"
)
cursor = db.cursor(dictionary=True)

# READ
@app.route("/")
def index():
    cursor.execute("""
        SELECT t.id_transaksi_anggi, p.nama_anggi,
                t.total_biaya_anggi, t.status_pembayaran_anggi, t.tgl_anggi
        FROM transaksi_anggi t
        JOIN pasien_anggi p
        ON t.id_pasien_anggi = p.id_pasien_anggi 
        """)
    data = cursor.fetchall()
    return render_template("index_anggi.html", data=data)

# CREATE
@app.route("/tambah", methods=["GET","POST"])
def tambah():
    cursor.execute("SELECT id_pasien_anggi, nama_anggi FROM pasien_anggi")
    pasien = cursor.fetchall()
    cursor.execute("SELECT id_rawat_anggi, id_pasien_anggi FROM rawat_inap_anggi")
    rawat_inap = cursor.fetchall()
    
    if request.method == "POST":
        cursor.execute("""
            INSERT INTO transaksi_anggi 
            (id_pasien_anggi, id_rawat_anggi, total_biaya_anggi, status_pembayaran_anggi, tgl_anggi)
            VALUES (%s, %s, %s, %s, %s)
            """, (
                request.form["pasien"],
                request.form.get("rawat_inap", None),
                request.form["total"],
                request.form["status"],
                request.form["tgl"]
            ))
        db.commit()
        return redirect("/")
    return render_template("form_anggi.html", pasien=pasien, rawat_inap=rawat_inap)

# UPDATE
@app.route("/edit/<id>", methods=["GET","POST"])
def edit(id):
    cursor.execute("SELECT id_pasien_anggi, nama_anggi FROM pasien_anggi")
    pasien = cursor.fetchall()
    cursor.execute("SELECT id_rawat_anggi, id_pasien_anggi FROM rawat_inap_anggi")
    rawat_inap = cursor.fetchall()
    
    if request.method == "POST":
        cursor.execute("""
            UPDATE transaksi_anggi SET
                id_pasien_anggi = %s,
                id_rawat_anggi = %s,
                total_biaya_anggi = %s,
                status_pembayaran_anggi = %s,
                tgl_anggi = %s
            WHERE id_transaksi_anggi = %s
            """, (
                request.form["pasien"],
                request.form.get("rawat_inap", None),
                request.form["total"],
                request.form["status"],
                request.form["tgl"],
                id
            ))
        db.commit()
        return redirect("/")
    cursor.execute("SELECT * FROM transaksi_anggi WHERE id_transaksi_anggi = %s", (id,))
    data = cursor.fetchone()
    return render_template("update_anggi.html", data=data, pasien=pasien, rawat_inap=rawat_inap)

# DELETE
@app.route("/hapus/<id>")
def hapus(id):
    cursor.execute("DELETE FROM transaksi_anggi WHERE id_transaksi_anggi = %s", (id,))
    db.commit()
    return redirect("/")

# DATA PASIEN
@app.route("/pasien")
def pasien():
    cursor.execute("SELECT * FROM pasien_anggi")
    data = cursor.fetchall()
    return render_template("pasien_anggi.html", pasien=data)

# CETAK PDF PASIEN
@app.route("/cetak_pasien")
def cetak_pasien():
    cursor.execute("SELECT id_pasien_anggi, nama_anggi FROM pasien_anggi")
    data = cursor.fetchall()

    class PDF(FPDF):
        def header(self):
            self.set_font('DejaVu', '', 16)
            self.set_text_color(30, 64, 175)
            self.cell(0, 10, "Laporan Data Pasien", ln=True, align='C')
            self.ln(2)
            self.set_draw_color(30, 64, 175)
            self.set_line_width(1)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)

        def footer(self):
            self.set_y(-15)
            self.set_font('DejaVu', '', 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, f'Halaman {self.page_no()}', align='C')

    pdf = PDF()
    # Tambahkan font SEBELUM add_page()
    pdf.add_font('DejaVu', '', os.path.join('fonts', 'DejaVuSans.ttf'), uni=True)
    pdf.set_font('DejaVu', '', 12)
    pdf.add_page()
    # Table header
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 10, "ID Pasien", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Nama Pasien", border=1, align='C', fill=True)
    pdf.ln()
    # Table body
    pdf.set_text_color(0, 0, 0)
    for row in data:
        pdf.cell(40, 10, str(row['id_pasien_anggi']), border=1, align='C')
        pdf.cell(120, 10, row['nama_anggi'], border=1)
        pdf.ln()
    pdf_path = "laporan_pasien.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)