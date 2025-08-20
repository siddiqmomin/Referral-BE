from odoo import models, fields,api
from odoo.exceptions import ValidationError

class Teams(models.Model):
    _name = 'ref.teams'
    _description = 'teams'
     
    title = fields.Char(required=True)
    components = fields.One2many('ref.teams.components.line', 'team_id', string='Custom Component') 



class ComponentsLine(models.Model):
    _name = 'ref.teams.components.line'
    _description = 'Components Line'
    _order = 'sequence_number'

    sequence_number = fields.Integer(string='Line Number', default=10)
    team_id = fields.Many2one('ref.teams', string='product', ondelete='cascade', index=True)
    component = fields.Selection(selection=[
        ('carousel', 'carousel'),
        ('carousel_2', 'carousel_2'),
        ('column', 'column'),
        ('text', 'text'),
        ('accordion', 'accordion'),
        ('banner', 'banner'),
        ('image_text', 'image_text'),
        ('image_text_2', 'image_text_2'),
        ('video', 'video'),
        ('video_text', 'video_text'),
        ('our_Teams','our_Teams'),
        ('banner1', 'banner1'),
    ])
    align_element = fields.Selection(selection=[('left', 'Left'), ('right', 'Right')])
    image_size = fields.Selection(selection=[('12', 'Large'), ('6', 'Medium'), ('3', 'Small')])
    gap_top = fields.Integer(default=1)
    gap_bottom = fields.Integer(default=1)   
    heading = fields.Html(translate=True)
    normal_heading = fields.Char()
    sub_heading = fields.Char()
    banner_horizontal_position = fields.Selection(selection=[('start', 'start'), ('end', 'end')])
    banner_horizontal_position_value = fields.Selection(selection=[
        ('25','25'),
        ('33.333333', '33'),
        ('50','50'),
        ('66.666667','66'),
        ('75','75'),
        ('100','100'),
    ])
    banner_vertical_position = fields.Selection(selection=[('top', 'top'), ('bottom', 'bottom')])
    banner_vertical_position_value = fields.Selection(selection=[
        ('25','25'),
        ('33.333333', '33'),
        ('50','50'),
        ('66.666667','66'),
        ('75','75'),
        ('100','100'),
    ])
    description =  fields.Html(translate=True)
    image = fields.Image()
    image_alternate_text = fields.Char()
    button_text = fields.Char()
    button_link = fields.Char()
    element_count = fields.Integer()
    video_type = fields.Selection(selection=[('video', 'Video'), ('link', 'Link')], default='link')
    video = fields.Binary(attachment=True)
    video_url = fields.Char()
    video_size = fields.Selection(selection=[('12', 'Large'), ('6', 'Medium'), ('3', 'Small')])
    video_auto_play = fields.Boolean()
    video_loop = fields.Boolean()
    video_hide_controlls = fields.Boolean()
    is_mortgage_calculator = fields.Boolean(default=False)
    is_downloadable = fields.Boolean(default=False)
    content = fields.One2many('ref.teams.content', 'component_id')


class Content(models.Model):
    _name = 'ref.teams.content'
    _description = 'Content for Teams Component'
    
    component_id = fields.Many2one('ref.teams.components.line', string='Components', ondelete='cascade', index=True)    
    field = fields.Selection(related="component_id.component")    
    heading = fields.Html(translate=True)
    description =  fields.Html(translate=True)
    image = fields.Image()
    image_alternate_text = fields.Char()
    icon = fields.Binary()
    icon_alternate_text = fields.Char()
    button_text = fields.Char()
    button_link = fields.Char()
    banner_horizontal_position = fields.Selection(selection=[('start', 'start'), ('end', 'end')])
    banner_horizontal_position_value = fields.Selection(selection=[
        ('25','25'),
        ('33.333333', '33'),
        ('50','50'),
        ('66.666667','66.'),
        ('75','75'),
        ('100','100'),
    ])
    banner_vertical_position = fields.Selection(selection=[('top', 'top'), ('bottom', 'bottom')])
    banner_vertical_position_value = fields.Selection(selection=[
        ('25','25'),
        ('33.333333', '33'),
        ('50','50'),
        ('66.666667','66'),
        ('75','75'),
        ('100','100'),
    ])




