from odoo import models, fields,api

class Services(models.Model):
    _name = 'ref.features'
    _description = 'features'

    title = fields.Char(string="Name")
    image = fields.Binary(string='Image')
    description =  fields.Text(string='Description')
    items_ids = fields.One2many('ref.features.growth', 'growth_us_id', string='Items')

    
    
    
class Services_your_growth(models.Model):
    _name = 'ref.features.growth'
    _description = 'features growth'

    title = fields.Char(string="Name", required=True, default='Default Title')
    image = fields.Binary(string='Image')
    description =  fields.Text(string='Description')
    growth_us_id = fields.Many2one('ref.features', string='Your Growth')

    
    
    