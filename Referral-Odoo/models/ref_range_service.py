from odoo import models, fields

class RefRange(models.Model):
    _name = 'ref.ranges'
    _description = 'Prize Ranges'
    _rec_name='prize_names'

    prize_names = fields.Char(string='Range Description', help='Description of the prize range')
    min_value = fields.Float(string='Minimum Value', help='Minimum value for this prize range')
    max_value = fields.Float(string='Maximum Value', help='Maximum value for this prize range')
    commission_percentage_ref_partner = fields.Float(string='Commission Percentage Referral Partner', help='Commission percentage for this range')
    commission_percentage_agent = fields.Float(string='Commission Percentage Agent', help='Commission percentage for this range')

