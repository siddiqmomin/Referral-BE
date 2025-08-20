from odoo import models, fields
class Teramandcondition(models.Model):
    _name = 'ref.term'
    _description = 'Term'

    heading = fields.Char(string='Heading')
    image = fields.Binary()
    
    faq_lines = fields.One2many('ref.term.line', 'term_id', string='term Lines')

class termLine(models.Model):
    _name = 'ref.term.line'
    _description = 'Term Line'

    question = fields.Char(string='Question')
    answer = fields.Text(string='Answer')
    term_id = fields.Many2one('ref.term', string='term')


class policy(models.Model):
    _name = 'ref.policy'
    _description = 'policy'

    heading = fields.Char(string='Heading')
    image = fields.Binary()
    
    faq_lines = fields.One2many('ref.policy.line', 'term_id', string='term Lines')

class policyLine(models.Model):
    _name = 'ref.policy.line'
    _description = 'Policy Line'

    question = fields.Char(string='Question')
    answer = fields.Text(string='Answer')
    term_id = fields.Many2one('ref.policy', string='term')