from odoo import models, fields

class HomeCounters(models.Model):
    _name = 'reference.home.counters'
    _description = 'Counters'
    _order = 'sequence_number'
    
    sequence_number = fields.Integer(string='Line Number', default=10)
    count = fields.Char(string='count')
    title = fields.Char(string='title')
    count_for = fields.Char(string='count for')