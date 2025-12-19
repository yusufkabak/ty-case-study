from app.routes.brokers import bp as brokers_bp
from app.routes.topics import bp as topics_bp
from app.routes.consumer_groups import bp as consumer_groups_bp

def register_routes(app):
    app.register_blueprint(brokers_bp)
    app.register_blueprint(topics_bp)
    app.register_blueprint(consumer_groups_bp)
