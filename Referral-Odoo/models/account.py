from odoo import models, fields, api
from odoo.exceptions import ValidationError
from odoo.http import request


class ReferralAccount(models.Model):
    _inherit = 'account.move'
    _description = "account Us page"

    ref_update = fields.Boolean(string="ref_update",default=True)
    
    
    def write(self, vals):
        res = super(ReferralAccount, self).write(vals)
        for record in self:
            if record.ref_update and record.state == 'posted' and 'state' in vals and record.move_type == "entry":
                user = request.env['res.users'].sudo().search([('id','=',record.partner_id.user_ids.id)])
                
                if user.id:
                    user.sudo().write({"total_withdraw" : user.total_withdraw + record.amount_total,
                    "total_pending" : user.total_pending - record.amount_total
                    })
                    self.write({'ref_update': False})

    