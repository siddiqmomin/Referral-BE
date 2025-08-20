from odoo import models, fields,api
import re
class Services(models.Model):
    _name = 'service.service'
    _description = 'services'

    range_id = fields.Many2one('ref.ranges', string="prize_range")
    name = fields.Char(string="Name", required=True)
    slug = fields.Char(string="Slug", compute='_compute_slug', store=True)
    service_image = fields.Binary(string='Service Image')
    description =  fields.Text(string='Description')
 
    @api.depends('name')
    def _compute_slug(self):
        for record in self:
            if record.name:
                record.slug = re.sub(r'[\W_]+', '-', record.name.lower()).strip('-')

    @api.depends('range_id')
    def _compute_commission(self):
        for record in self:
            if record.range_id:
                min_value = record.range_id.min_value  
                commission_percentage = record.range_id.commission_percentage
                record.commission_amount = (min_value * commission_percentage) / 100
            else:
                record.commission_amount = 0.0

    commission_amount = fields.Float(string='Commission Amount', compute='_compute_commission', store=True)            
    
    components = fields.One2many('service.service.components.line', 'service_id', string='Custom Component') 

class ComponentsLine(models.Model):
    _name = 'service.service.components.line'
    _description = 'Components Line'
    _order = 'sequence_number'
    sequence_number = fields.Integer(string='Line Number', default=10)
    service_id = fields.Many2one('service.service', string='product', required=True, ondelete='cascade', index=True)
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
        ('image_text_3', 'image_text_3'),
        ('heading1','heading1'),
        ('process','process'),
        ('image_text_4', 'image_text_4'),
        ('image_text_5', 'image_text_5'),
        ('text_1', 'text_1'),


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
    content = fields.One2many('service.service.content', 'component_id')
    background_image = fields.Binary(string='Background Image')
    label = fields.Char(string='Label')

class Content(models.Model):
    _name = 'service.service.content'
    _description = 'Content for Service Component'
    
    component_id = fields.Many2one('service.service.components.line', string='Components', required=True, ondelete='cascade', index=True)    
    field = fields.Selection(related="component_id.component")    
    heading = fields.Char()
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
    
