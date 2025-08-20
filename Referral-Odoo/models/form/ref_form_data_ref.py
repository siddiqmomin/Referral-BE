from odoo import models, fields, api
from odoo.http import request
from datetime import datetime, timedelta

class FormData(models.Model):
    _name = 'referral.assetform'
    _description = 'form data'
    
    title = fields.Char(string="title") 
    label = fields.Char(string="Label") 
    heading=fields.Char(string="Heading",)
    slogan=fields.Char(string="Slogan")
    description=fields.Text(string="Description")
    back_image=fields.Binary(string="Image")
    
    
class ReferalFeedback(models.Model):
    _name = 'referral.feedback'
    _description = 'form data'
    
    feedback = fields.Char(string="feedback") 
    crm_lead_id = fields.Many2one('crm.lead', string='Lead') 
    referral_partner = fields.Many2one('res.users', string="Referral Partner")
    is_read = fields.Boolean('Is Read',default = True)
    is_system = fields.Boolean('Is System',default = True)



class CrmLeads(models.Model):
    _inherit = 'crm.lead'
    
    token = fields.Char(string="Token", help="Stores the token for session management")
    service_id = fields.Many2one('service.service', string='Service')
    message = fields.Char(string="Message")
    agent_assigned_date = fields.Datetime(string=" Agent Assigned Date", default=fields.Datetime.now)
    expected_budget = fields.Char(string="Expected Budget")
    co_ordinator = fields.Many2many('res.users', string="Co-ordinator", help="Select a co-ordinator from users")
    referral_partner = fields.Many2one('res.users', string="Referral Partner", help="Select a referral partner from users")
    agent_id = fields.Many2one('res.users', string="Agent", help="Select a referral partner from users")
    prize_range_id = fields.Many2one('ref.ranges', string='Prize Ranges')
    commission_amount = fields.Float(string='Commission Amount')
    commission_percentage = fields.Float(string='Commission Per ref partner')
    commission_percentage_agent = fields.Float(string='Commission Per agent')
    deal_done = fields.Char(string="Deal Prize")
    all_feedback = fields.One2many('referral.feedback', 'crm_lead_id',string="all feedback")
    escalation_count = fields.Integer('Escalation count')


    def write(self, vals):
        res = super(CrmLeads, self).write(vals)
        for record in self:
            if record.stage_id.is_won:
                statement_refpartner = request.env['ref.statement'].sudo().create({
                    "user_id" : record.referral_partner.id,
                    "lead_id" : record.id,
                    "commission" : (int(record.expected_budget)/100) * record.commission_percentage,
                    "lead_name" : record.name,
                    "service_name" : record.service_id.name
                })
                statement_agent = request.env['ref.statement'].sudo().create({
                    "user_id" : record.agent_id.id,
                    "lead_id" : record.id,
                    "commission" : (int(record.expected_budget)/100) * record.commission_percentage_agent,
                    "lead_name" : record.name,
                    "service_name" : record.service_id.name
                })
                user_refpartner = request.env['res.users'].sudo().search([('id','=',record.referral_partner.id )],limit=1)
                if user_refpartner:
                    total = 0
                    for state in user_refpartner.statement_ids:
                        total += state.commission
                    user_refpartner.sudo().write({
                        "total_commission" : total,
                        "total_pending" : (total - user_refpartner.total_withdraw)
                    })

                user_agent = request.env['res.users'].sudo().search([('id','=',record.agent_id.id )],limit=1)
                if user_agent:
                    total = 0
                    for state in user_agent.statement_ids:
                        total += state.commission
                    user_agent.sudo().write({
                        "total_commission" : total,
                        "total_pending" : (total - user_agent.total_withdraw)
                    })
    
    # @api.model
    # def notify_noaction_coordinate(self):
    #     try:
    #         leads = self.env['crm.lead'].sudo().search([("agent_id","=",False),("referral_partner","!=",False)])

    #         lead_escalation = request.env['ir.config_parameter'].sudo().get_param('lead_escalation')
    #         lead_escalation_hour = int(lead_escalation)
    #         print(f"leadsleads:{leads}")
    #         for lead in leads:
    #             today = datetime.now()
    #             updated_date = lead.create_date + timedelta(hours=lead_escalation_hour)
    #             if today > updated_date:
    #                 print("aaaass")

    #     except Exception as e:
    #         print("error{e}")

