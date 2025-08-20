from odoo import models, fields, api




class CompanyDetails(models.Model):
    _inherit = 'res.company'
    
     
    water_mark_submit_mail = fields.Char(string="Submission Mail Watermark")
    water_mark_approval_mail = fields.Char(string="Approvaled Mail Watermark")
    water_mark_reject_mail = fields.Char(string="Rejected Mail Watermark")
    mail_banner_url = fields.Char(string="Mail Banner")
    whatsapp_logo = fields.Binary(string="WhatsApp Logo")
    twitter_logo = fields.Binary(string="Twitter Logo")
    instagram_logo = fields.Binary(string="Instagram Logo")
    linkedin_logo = fields.Binary(string="LinkedIn Logo")
    youtube_logo = fields.Binary(string="Youtube Logo")
    facebook_logo = fields.Binary(string="Facebook Logo")
    phone_logo = fields.Binary(string="Phone Logo")
    email_logo = fields.Binary(string="Email Logo")
    address_logo = fields.Binary(string="Address Logo")


   





