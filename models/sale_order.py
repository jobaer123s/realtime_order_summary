from odoo import models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_show_order_summary(self):
        return {
            "type": "ir.actions.client",
            "tag": "order_summary.modal",  # will match JS registry
            "params": {
                "order_id": self.id,
                "delivery_ids": self.picking_ids.ids,
                "product_ids": self.order_line.mapped("product_id").ids,
            }
        }

