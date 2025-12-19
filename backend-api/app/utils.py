from app.config import settings

def build_kafka_conf() -> dict:
    conf = {
        "bootstrap.servers": settings.kafka_bootstrap_servers,
        "security.protocol": settings.kafka_security_protocol,
        "request.timeout.ms": settings.kafka_request_timeout_ms,
    }

    if settings.kafka_sasl_mechanism:
        conf["sasl.mechanisms"] = settings.kafka_sasl_mechanism
    if settings.kafka_sasl_username:
        conf["sasl.username"] = settings.kafka_sasl_username
    if settings.kafka_sasl_password:
        conf["sasl.password"] = settings.kafka_sasl_password

    # TLS options (if SASL_SSL)
    if settings.kafka_ssl_ca_location:
        conf["ssl.ca.location"] = settings.kafka_ssl_ca_location
    if settings.kafka_ssl_certificate_location:
        conf["ssl.certificate.location"] = settings.kafka_ssl_certificate_location
    if settings.kafka_ssl_key_location:
        conf["ssl.key.location"] = settings.kafka_ssl_key_location
    if settings.kafka_ssl_key_password:
        conf["ssl.key.password"] = settings.kafka_ssl_key_password

    return conf
