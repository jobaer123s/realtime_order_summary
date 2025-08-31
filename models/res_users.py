from odoo import models, api
import jwt
import time

SECRET_KEY = "1234243345611"

class ResUsers(models.Model):
    _inherit = 'res.users'

    @classmethod
    def authenticate(cls, db, credential, user_agent_env):
        auth_info = super().authenticate(db, credential, user_agent_env)
        uid = auth_info.get("uid")
        if uid:
            # generate JWT for this user
            exp_time = int(time.time()) + 3600  # 1 hour validity
            payload = {
                "uid": uid,
                "login": auth_info.get("login"),
                "exp": exp_time
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
            # store it in ir.config_parameter
            with cls.pool.cursor() as cr:
                env = api.Environment(cr, uid, {})
                env['ir.config_parameter'].sudo().set_param("order_summary.api_jwt", token)

        return auth_info
