from pathlib import Path
from datetime import datetime, timedelta, timezone
import ipaddress
import tkinter as tk
from tkinter import messagebox, scrolledtext

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa


BASE_DIR = Path(__file__).resolve().parent.parent
CERT_DIR = BASE_DIR / "certs"

CERT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#24152f"
FRAME = "#311b45"
TXT = "#ffe8ff"


class CertificateGUI:

    def __init__(self, root):
        self.root = root

        root.title("Cryptomania X.509 Mini-CA")
        root.geometry("900x700")
        root.configure(bg=BG)

        self.cn_var = tk.StringVar(value="localhost")
        self.org_var = tk.StringVar(value="Cryptomania Server")
        self.country_var = tk.StringVar(value="MX")
        self.keysize_var = tk.IntVar(value=2048)

        self.build_ui()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Cryptomania X.509 Mini-CA",
            bg=BG,
            fg=TXT,
            font=("Arial", 20, "bold")
        )
        title.pack(pady=15)

        frame = tk.Frame(self.root, bg=FRAME)
        frame.pack(fill="x", padx=20, pady=10)

        tk.Label(frame, text="Common Name", bg=FRAME, fg=TXT).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.cn_var, width=40).grid(row=0, column=1)

        tk.Label(frame, text="Organization", bg=FRAME, fg=TXT).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.org_var, width=40).grid(row=1, column=1)

        tk.Label(frame, text="Country", bg=FRAME, fg=TXT).grid(row=2, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.country_var, width=10).grid(row=2, column=1, sticky="w")

        radio_frame = tk.Frame(frame, bg=FRAME)
        radio_frame.grid(row=3, column=1, sticky="w")

        tk.Radiobutton(radio_frame, text="2048", variable=self.keysize_var, value=2048, bg=FRAME, fg=TXT).pack(side="left")
        tk.Radiobutton(radio_frame, text="4096", variable=self.keysize_var, value=4096, bg=FRAME, fg=TXT).pack(side="left")

        button_frame = tk.Frame(self.root, bg=BG)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Generate Root CA", command=self.generate_root_ca).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Generate Server Certificate", command=self.generate_server_certificate).grid(row=0, column=1, padx=10)
        tk.Button(button_frame, text="View Certificate", command=self.view_certificate).grid(row=0, column=2, padx=10)

        self.output = scrolledtext.ScrolledText(self.root, height=25)
        self.output.pack(fill="both", expand=True, padx=20, pady=20)

    def generate_root_ca(self):
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=self.keysize_var.get()
        )

        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "MX"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Cryptomania Root CA"),
            x509.NameAttribute(NameOID.COMMON_NAME, "Cryptomania Root CA")
        ])

        certificate = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(private_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.now(timezone.utc))
            .not_valid_after(datetime.now(timezone.utc) + timedelta(days=3650))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .sign(private_key, hashes.SHA256())
        )

        (CERT_DIR / "rootCA.key").write_bytes(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

        (CERT_DIR / "rootCA.pem").write_bytes(
            certificate.public_bytes(serialization.Encoding.PEM)
        )

        messagebox.showinfo("Success", "Root CA generated successfully")

    def generate_server_certificate(self):
        root_key_path = CERT_DIR / "rootCA.key"
        root_cert_path = CERT_DIR / "rootCA.pem"

        if not root_key_path.exists() or not root_cert_path.exists():
            messagebox.showerror("Error", "Generate Root CA first")
            return

        root_key = serialization.load_pem_private_key(root_key_path.read_bytes(), password=None)
        root_cert = x509.load_pem_x509_certificate(root_cert_path.read_bytes())

        server_key = rsa.generate_private_key(public_exponent=65537, key_size=self.keysize_var.get())

        subject = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, self.country_var.get()),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, self.org_var.get()),
            x509.NameAttribute(NameOID.COMMON_NAME, self.cn_var.get())
        ])

        certificate = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(root_cert.subject)
            .public_key(server_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.now(timezone.utc))
            .not_valid_after(datetime.now(timezone.utc) + timedelta(days=365))
            .add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName("localhost"),
                    x509.IPAddress(ipaddress.ip_address("127.0.0.1"))
                ]),
                critical=False
            )
            .sign(root_key, hashes.SHA256())
        )

        (CERT_DIR / "server.key").write_bytes(
            server_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

        pem_data = certificate.public_bytes(serialization.Encoding.PEM)
        (CERT_DIR / "server.pem").write_bytes(pem_data)
        (CERT_DIR / "server.cer").write_bytes(pem_data)

        messagebox.showinfo("Success", "Server certificate generated successfully")

    def view_certificate(self):
        cert_path = CERT_DIR / "server.pem"

        if not cert_path.exists():
            messagebox.showerror("Error", "Generate a server certificate first")
            return

        certificate = x509.load_pem_x509_certificate(cert_path.read_bytes())

        info = (
    f"Subject:\n{certificate.subject.rfc4514_string()}\n\n"
    f"Issuer:\n{certificate.issuer.rfc4514_string()}\n\n"
    f"Serial Number:\n{certificate.serial_number}\n\n"
    f"Valid From:\n{certificate.not_valid_before_utc.isoformat()}\n\n"
    f"Valid To:\n{certificate.not_valid_after_utc.isoformat()}\n"
)

        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, info)


if __name__ == "__main__":
    root = tk.Tk()
    CertificateGUI(root)
    root.mainloop()

