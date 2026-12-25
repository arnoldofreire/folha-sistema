import base64
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import pkcs12

ARQ_CERTIFICADOS = Path("certificados_clientes.json")


def carregar_certificados():
    if ARQ_CERTIFICADOS.exists():
        return json.loads(ARQ_CERTIFICADOS.read_text(encoding="utf-8"))
    return []


def salvar_certificados(dados):
    ARQ_CERTIFICADOS.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _validade_cert(cert):
    dt = getattr(cert, "not_valid_after_utc", None)
    if dt is None:
        dt = cert.not_valid_after.replace(tzinfo=timezone.utc)
    return dt.strftime("%Y-%m-%d")


def _titular_cert(cert):
    try:
        cn = cert.subject.get_attributes_for_oid(x509.oid.NameOID.COMMON_NAME)
        if cn:
            return cn[0].value
    except Exception:
        pass
    return cert.subject.rfc4514_string()


def validar_certificado(caminho_pfx, senha):
    try:
        pfx_data = Path(caminho_pfx).read_bytes()
        _, certificate, _ = pkcs12.load_key_and_certificates(
            pfx_data, senha.encode("utf-8")
        )
        return {
            "valido": True,
            "valido_ate": _validade_cert(certificate),
            "titular": _titular_cert(certificate),
            "serial": hex(certificate.serial_number),
        }
    except Exception as e:
        return {"valido": False, "erro": str(e)}


def adicionar_certificado(nome_cliente, caminho_pfx, senha):
    info = validar_certificado(caminho_pfx, senha)
    if not info["valido"]:
        raise ValueError(f"Certificado invalido: {info['erro']}")

    registro = {
        "cliente": nome_cliente,
        "arquivo": Path(caminho_pfx).name,
        "caminho": str(Path(caminho_pfx).resolve()),
        "senha_b64": base64.b64encode(senha.encode("utf-8")).decode("ascii"),
        "valido_ate": info["valido_ate"],
        "titular": info["titular"],
        "serial": info["serial"],
        "adicionado_em": datetime.now().isoformat(timespec="seconds"),
    }
    certs = carregar_certificados()
    certs.append(registro)
    salvar_certificados(certs)
    return registro


def assinar_xml_com_certificado(xml_texto, caminho_pfx, senha):
    """Assina o XML com RSA-SHA256 usando certificado A1 (.pfx/.p12) sem lxml."""
    pfx_data = Path(caminho_pfx).read_bytes()
    private_key, certificate, _ = pkcs12.load_key_and_certificates(
        pfx_data, senha.encode("utf-8")
    )

    cert_der = certificate.public_bytes(serialization.Encoding.DER)
    cert_b64 = base64.b64encode(cert_der).decode("ascii")

    root = ET.fromstring(xml_texto)
    ET.indent(root, space="  ")
    corpo_xml = ET.tostring(root, encoding="utf-8")

    digest = sha256(corpo_xml).digest()
    digest_b64 = base64.b64encode(digest).decode("ascii")

    signed_info = (
        "<SignedInfo>"
        '<CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>'
        '<SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>'
        '<Reference URI="">'
        '<DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/>'
        f"<DigestValue>{digest_b64}</DigestValue>"
        "</Reference>"
        "</SignedInfo>"
    ).encode("utf-8")

    assinatura = private_key.sign(signed_info, padding.PKCS1v15(), hashes.SHA256())
    sig_b64 = base64.b64encode(assinatura).decode("ascii")

    sig_xml = (
        '<Signature xmlns="http://www.w3.org/2000/09/xmldsig#">'
        + signed_info.decode("utf-8")
        + f"<SignatureValue>{sig_b64}</SignatureValue>"
        + "<KeyInfo><X509Data><X509Certificate>"
        + cert_b64
        + "</X509Certificate></X509Data></KeyInfo>"
        + "</Signature>"
    )

    texto = corpo_xml.decode("utf-8")
    pos = texto.rfind("</")
    if pos != -1:
        xml_final = texto[:pos] + sig_xml + texto[pos:]
    else:
        xml_final = texto + sig_xml
    return xml_final