from odoo import models, fields, api
from odoo import re

class Newsletter(models.Model):
    _name = 'ref.newsletter'
    _description = 'Newsletter'

    bgimage = fields.Binary(string="Background Image", required=True)
    image = fields.Binary(string="Image")
    heading = fields.Char(string="Heading")
    subheading = fields.Char(string="Subheading")

class HearderMenu(models.Model):
    _name = 'ref.headermenu'
    _description = 'Header Menu'
    _order = 'sequence_number'


    sequence_number = fields.Integer(string='Line Number', default=10 )
    title = fields.Char(string="Title")
    link = fields.Char(string="link")
    is_active = fields.Boolean(string="Is Active")
    # button_text =fields.Char(string="Button text")
    # button_link =fields.Char(string="Button link")
    # logo = fields.Binary(string="Header Logo")
    is_button = fields.Boolean(string="Is Button")

    submenu = fields.One2many('ref.headersubmenu', 'menu_id', string='Sub Meun')

class HearderSubMenu(models.Model):
    _name = 'ref.headersubmenu'
    _description = 'Header Sub Menu'

    title = fields.Char(string="Title")
    is_active = fields.Boolean(string="Is Active")
    link = fields.Char(string="link")
    slug = fields.Char(string="link")
    menu_id = fields.Many2one('ref.headermenu', string='Menu')

    @api.depends('title')
    def _compute_slug(self):
        for record in self:
            if record.title:
                record.slug = re.sub(r'[\W_]+', '-', record.title.lower()).strip('-')