from odoo import models, fields

class FooterRef(models.Model):
    _name = 'ref.footer'
    _description = 'Footer'
    
    logo_image=fields.Binary(string='Logo_Image')
    logo_alt_text=fields.Char(string='Logo_Alt_Text')
    copyrights=fields.Char(string='Copyright')
    footer_text=fields.Char(string='Link_Text')
    section =fields.One2many('ref.footer.table', 'footer_id', string='Section')


class FooterRef(models.Model):
    _name = 'ref.footer.table'
    _description = 'Footer'
    
    link = fields.Char(string='Link')
    text= fields.Char(string='Text')   
    footer_id = fields.Many2one('ref.footer', string='Footer') 