from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def merge_duplicate_product_lines(self):
        auto_merge_po_line = self.env['ir.config_parameter'].sudo().get_param('merge_po_line.auto_merge_po_line', False)
        if bool(auto_merge_po_line):
            for order in self:
                for line in order.order_line:
                    if line.id in order.order_line.ids:
                        line_ids = order.order_line.filtered(lambda m: m.product_id.id == line.product_id.id)
                        line_ids[0].product_qty = sum(line_ids.mapped('product_qty'))
                        line_ids[1:].unlink()

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        orders.merge_duplicate_product_lines()
        return orders

    def write(self, vals):
        res = super().write(vals)
        self.merge_duplicate_product_lines()
        return res
