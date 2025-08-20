from odoo import models, fields

class InfoSection(models.Model):
    _name = 'reference.home.info.section'
    _description = 'Info Section'
    _order = 'sequence_number'
    
    sequence_number = fields.Integer(string='Line Number', default=10)
    image = fields.Binary()
    slogan = fields.Char(string='Slogan')
    heading = fields.Char(string='Heading')
    subheading = fields.Char(string='Subheading')
    paragraph = fields.Char(string='Paragraph')
    image_position = fields.Selection(
        selection=[('Left', 'Left'), ('Right', 'Right')],
        required=True
    )