from odoo import models, fields
 
class SocialMedia(models.Model):
    _name = "ref.teams.socialmedia"
    _description = "Social media for Team Members"
    _rec_name = 'title'
     
    title= fields.Char( string='Social Media Titles')
    icon = fields.Binary(required=True)

class Designation(models.Model):
    _name = 'ref.teams.memberes'
    _description = 'Team members'
    
    name =fields.Char(string='Name')
    designation = fields.Char(string='Designation', required=True)
    description = fields.Text(string='Description')
    image = fields.Binary(string='Image')
    alter_image_text = fields.Text(string='Alter Image Text')
    social_media_ids = fields.One2many('ref.teams.socialmedia.accounts', 'section_id', string='Social Media Links')

class SocialMediaAccounts(models.Model):
    _name = "ref.teams.socialmedia.accounts"
    _description = "Social media for Team Members"

    section_id = fields.Many2one("ref.teams.memberes", required=True, string="Section")
    link = fields.Char(required=True)
    social_media = fields.Many2one("ref.teams.socialmedia")


 