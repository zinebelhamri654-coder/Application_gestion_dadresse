"""
app.py — Flask Partie 6 + 7
Colonnes : nom, prenom, telephone, email
+ envoi email et WhatsApp (Partie 7)
Lancer : python app.py  →  http://127.0.0.1:5000
Login  : admin / admin123
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
import database as db
import email_service
import whatsapp_service
import csv, io
from functools import wraps

app = Flask(__name__)
app.secret_key = "carnet_flask_p6_secret"


@app.before_request
def init():
    db.initialiser_db()
    db.initialiser_admin_par_defaut()


def login_requis(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


# ── Auth ───────────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if db.verifier_admin(username, password):
            session["admin"] = username
            flash(f"Bienvenue, {username} !", "success")
            return redirect(url_for("index"))
        flash("Identifiants incorrects.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Déconnexion réussie.", "info")
    return redirect(url_for("login"))


# ── Contacts ───────────────────────────────────────────────────────────────────

@app.route("/")
@login_requis
def index():
    recherche = request.args.get("q", "").strip()
    contacts  = db.lister_contacts(recherche)
    return render_template("index.html", contacts=contacts,
                           recherche=recherche, admin=session["admin"])


@app.route("/ajouter", methods=["GET", "POST"])
@login_requis
def ajouter():
    if request.method == "POST":
        nom       = request.form.get("nom", "").strip()
        prenom    = request.form.get("prenom", "").strip()
        telephone = request.form.get("telephone", "").strip()
        email     = request.form.get("email", "").strip()
        if not all([nom, prenom, telephone, email]):
            flash("Tous les champs sont obligatoires.", "warning")
        else:
            ok, msg = db.ajouter_contact(nom, prenom, telephone, email)
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("index"))
    return render_template("form_contact.html", action="Ajouter",
                           contact=None, admin=session["admin"])


@app.route("/modifier/<int:cid>", methods=["GET", "POST"])
@login_requis
def modifier(cid):
    contact = db.get_contact(cid)
    if not contact:
        flash("Contact introuvable.", "danger")
        return redirect(url_for("index"))
    if request.method == "POST":
        nom       = request.form.get("nom", "").strip()
        prenom    = request.form.get("prenom", "").strip()
        telephone = request.form.get("telephone", "").strip()
        email     = request.form.get("email", "").strip()
        if not all([nom, prenom, telephone, email]):
            flash("Tous les champs sont obligatoires.", "warning")
        else:
            ok, msg = db.modifier_contact(cid, nom, prenom, telephone, email)
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("index"))
    return render_template("form_contact.html", action="Modifier",
                           contact=contact, admin=session["admin"])


@app.route("/supprimer/<int:cid>", methods=["POST"])
@login_requis
def supprimer(cid):
    ok, msg = db.supprimer_contact(cid)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("index"))


@app.route("/contact/<int:cid>")
@login_requis
def detail(cid):
    contact = db.get_contact(cid)
    if not contact:
        flash("Contact introuvable.", "danger")
        return redirect(url_for("index"))
    notice = request.args.get('notice')
    if notice == 'email':
        flash(f"Email envoyé à {contact['email']} ✅", "success")
    elif notice == 'whatsapp':
        flash(f"Message WhatsApp envoyé à {contact['telephone']} ✅", "success")
    return render_template("detail.html", contact=contact, admin=session["admin"])


# ── Partie 7 : Envoyer message ─────────────────────────────────────────────────

@app.route("/message/<int:cid>", methods=["GET", "POST"])
@login_requis
def envoyer_message(cid):
    contact = db.get_contact(cid)
    if not contact:
        flash("Contact introuvable.", "danger")
        return redirect(url_for("index"))

    return render_template("contact_message.html", contact=contact, admin=session["admin"])


# ── Export CSV ─────────────────────────────────────────────────────────────────

@app.route("/export_csv")
@login_requis
def export_csv():
    contacts = db.lister_contacts()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Nom", "Prénom", "Téléphone", "Email"])
    for c in contacts:
        writer.writerow([c["id"], c["nom"], c["prenom"], c["telephone"], c["email"]])
    output.seek(0)
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=contacts.csv"})


if __name__ == "__main__":
    app.run(debug=True)