from odoo import models, fields



class BannerGroup(models.Model):
    _name = 'banner.group'
    _description = 'Banner Group'

    name = fields.Char(string='Group Name',)
    description = fields.Text(string='Group Description')
    banner_ids = fields.One2many('banner.banner', 'group_id', string='Banners')
class Banner(models.Model):
    _name = 'banner.banner'
    _description = 'Banner'
    
    slogan = fields.Char(string='Slogan')
    title = fields.Char(string='Title')
    subtitle = fields.Char(string='Subtitle')
    banner_type = fields.Selection(
        selection=[('Image', 'Image'), ('Video', 'Video')],

    )
    image = fields.Binary()
    video = fields.Binary()
    
    button_text = fields.Char('Button text')
    button_link = fields.Char('Button link')
    group_id = fields.Many2one('banner.group', string='Banner Group')

    
class WhyChoose(models.Model):
    _name = 'why.choose'
    _description = 'Why Choose'

    title = fields.Char(string='Title')
    items_ids = fields.One2many('why.choose.item', 'why_choose_id', string='Items')

class WhyChooseItem(models.Model):
    _name = 'why.choose.item'
    _description = 'Why Choose Item'

    heading = fields.Char(string='Heading')
    image = fields.Binary(string='Image')
    why_choose_id = fields.Many2one('why.choose', string='Why Choose')
    
    
class AboutUs(models.Model):
    _name = 'about.us'
    _description = 'About us'

    title = fields.Char(string='Title')
    items_ids = fields.One2many('about.us.item', 'about_us_id', string='Items')
  
class AboutUsItem(models.Model):
    _name = 'about.us.item'
    _description = 'About Us Item'

    heading = fields.Char(string='Heading')
    image = fields.Binary(string='Image')
    subheading = fields.Char(string='Sub Heading')
    button_text = fields.Char('Button text')
    button_link = fields.Char('Button link')
    about_us_id = fields.Many2one('about.us', string='About us')
    
    
    
class How_it_work(models.Model):
    _name = 'how.it.work'
    _description = 'How It Work'

    heading = fields.Char(string='Heading')
    items_ids = fields.One2many('how.it.work.item', 'how_it_item_id', string='Items')
  
class How_it_workItem(models.Model):
    _name = 'how.it.work.item'
    _description = 'How It Work Item'

    title = fields.Char(string='Title')
    image = fields.Binary(string='Image')
    number = fields.Integer(string='Number')
    description = fields.Char('Description')
    how_it_item_id = fields.Many2one('how.it.work', string='How it Work')
    
    
    
    
class BannerGroups(models.Model):
    _name = 'banner.groups'
    _description = 'Banner Group'

    name = fields.Char(string='Name')
    description = fields.Text(string='Description')
    banner_ids = fields.One2many('banner.banners', 'group_id', string='Banners')
class Banners(models.Model):
    _name = 'banner.banners'
    _description = 'Banner'
    
    slogan = fields.Char(string='Slogan')
    title = fields.Char(string='Title')
    subtitle = fields.Char(string='Subtitle')
     
    image = fields.Binary()
    button_text = fields.Char('Button text')
    button_link = fields.Char('Button link')
    group_id = fields.Many2one('banner.groups', string='Banner Group')