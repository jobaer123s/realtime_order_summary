from odoo import http
from odoo.http import request
import jwt
import time,json
import logging
_logger = logging.getLogger(__name__)

SECRET_KEY = "1234243345611"

class OrderSummaryController(http.Controller):

    @http.route('/api/v1/order-summary-token', type="http", auth="user", methods=["POST"], csrf=False)
    def get_order_summary_token(self):
        token = request.env['ir.config_parameter'].sudo().get_param("order_summary.api_jwt")
        if not token:
            _logger.warning("No JWT token found in ir.config_parameter")
            return request.make_response(
                json.dumps({"error": "No token found"}),
                status=404,
                headers={"Content-Type": "application/json"}
            )
        return request.make_response(
            json.dumps({"access_token": token}),
            headers={"Content-Type": "application/json"}
        )

    @http.route('/api/v1/order-summary', type="json", auth="user")
    def order_summary(self, delivery_ids=None, product_templates=None, sale_id=None, **kwargs):
        bearer_token = request.httprequest.headers.get('Authorization')
        if not bearer_token:
            return {"error": "Missing Authorization header"}, 401
        print('bearer_token---', bearer_token)
        token = bearer_token.replace("Bearer ", "")
        payload = self._validate_jwt(token)
        if not payload:
            return {"error": "Invalid or expired token"}, 401

        print('order_summary--',sale_id, product_templates, delivery_ids)
        domain = []
        if sale_id:
            sale_id = request.env['sale.order'].sudo().browse(sale_id)
            delivery_ids = sale_id.picking_ids.ids

        if delivery_ids:
            domain.append(("picking_id", "in", delivery_ids))

        if product_templates:
            domain.append(("product_id.product_tmpl_id.id", "in", product_templates))

        data = []
        if delivery_ids and domain:
            moves = request.env['stock.move'].sudo().search(domain)
            print('moves',domain, moves, sale_id, delivery_ids)

            for move in moves:
                data.append({
                    "id": move.id,
                    "delivery_name": move.picking_id.name,
                    "product_name": move.product_id.product_tmpl_id.name,
                    "ordered_qty": move.product_uom_qty,
                    "delivered_qty": move.quantity,
                    "delivery_state": move.picking_id.state,
                })
            print('data------------',data)
        return data

    def _validate_jwt(self, token):
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            if payload.get("exp", 0) < int(time.time()):
                return False
            return payload
        except Exception as e:
            return False
