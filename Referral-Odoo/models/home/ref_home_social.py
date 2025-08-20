from odoo import models, fields

class SocialMedia(models.Model):
    _name = 'reference.home.social'
    _description = 'Social media'
    _order = 'sequence_number'
    
    sequence_number = fields.Integer(string='Line Number', default=10)
    icon = fields.Binary(string='Icon')
    link = fields.Char(string='Link')
    name = fields.Char(string='Name')