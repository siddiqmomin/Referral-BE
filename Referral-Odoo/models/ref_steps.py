from odoo import models, fields,api

class Referralsteps(models.Model):
    _name = 'steps.steps'
    _description = 'steps'

    name = fields.Char(string='Name')
    step_image = fields.Binary(string='Step Image')
    title = fields.Char(string='Title')
    description =fields.Text(string='Description')
    link = fields.Char(string='Link')