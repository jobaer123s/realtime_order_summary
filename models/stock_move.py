from odoo import models, api

class StockMove(models.Model):
    _inherit = "stock.move"

    def notify_order_summary_change(self, record=None):
        print('create_uid',self, self.create_uid, self.picking_id.sale_id.picking_ids.ids)
        self.create_uid._bus_send(
            'order_summary_channel',
            {'message': 'Stock move updated', 'sale_id': self.picking_id.sale_id.id},
        )
        # self.env['bus.bus'].sendone(
        #     'order_summary_channel',
        #     {'message': 'Stock move updated', 'move_ids': self.ids}
        # )

    def write(self, vals):
        res = super().write(vals)
        self.notify_order_summary_change()
        return res

    @api.model_create_multi
    def create(self, vals):
        record = super().create(vals)
        record.notify_order_summary_change(record)
        return record
