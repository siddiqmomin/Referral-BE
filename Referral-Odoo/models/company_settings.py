from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    referral_comapany_id = fields.Many2one('res.company', string='Company of The Referral', required=True, config_parameter="referral_comapany_id")
    agent_commission = fields.Float(string='Agent Commission',
    config_parameter="referral_agent_commission")
    partner_commission = fields.Float(string='Referral Partner Commission',
    config_parameter="referral_partner_commission")
    total_target=fields.Float(string='Total Target' ,config_parameter="all_total_target")
    lead_escalation = fields.Float(string='Lead Escalation Hours',
    config_parameter="lead_escalation")
    partner_lost_lead = fields.Integer(string='Referral Partner Lost Lead count',
    config_parameter="partner_lost_lead")