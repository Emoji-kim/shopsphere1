from app.extensions import jwt


def register_jwt_callbacks(app):
    from app.models.token_blocklist import TokenBlocklist

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        return TokenBlocklist.query.filter_by(jti=jti).first() is not None

    @jwt.revoked_token_loader
    def revoked_token_response(jwt_header, jwt_payload):
        from app.utils.response import error_response

        return error_response("Token has been revoked. Please log in again.", status_code=401)

    @jwt.expired_token_loader
    def expired_token_response(jwt_header, jwt_payload):
        from app.utils.response import error_response

        return error_response("Token has expired. Please log in again.", status_code=401)

    @jwt.invalid_token_loader
    def invalid_token_response(reason):
        from app.utils.response import error_response

        return error_response("Invalid token.", status_code=401)

    @jwt.unauthorized_loader
    def missing_token_response(reason):
        from app.utils.response import error_response

        return error_response("Authorization token is required.", status_code=401)
