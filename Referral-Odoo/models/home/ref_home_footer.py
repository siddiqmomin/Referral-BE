from odoo import models, fields,api
import re


class FooterHomepage(models.Model):
    _name = 'ref.homepage.footer'
    _description = 'Footer'
    
    heading=fields.Char(string='Heading')
    description=fields.Char(string='Description')
    link_heading=fields.Char(string='Link Heading')
    contact_heading = fields.Char(string='Conatct Heading')
    twitter_logo = fields.Binary(string="Twitter Logo")
    instagram_logo = fields.Binary(string="Instagram Logo")
    linkedin_logo = fields.Binary(string="LinkedIn Logo")
    youtube_logo = fields.Binary(string="Youtube Logo")
    facebook_logo = fields.Binary(string="Facebook Logo")
    phone_logo = fields.Binary(string="Phone Logo")
    email_logo = fields.Binary(string="Email Logo")
    address_logo = fields.Binary(string="Address Logo")
    company_logo = fields.Binary(string="Company Logo")
    address =fields.Html(string="Address")
    
    section =fields.One2many('ref.footer.homepage.data', 'footer_ids', string='Section')
    
class FooterRefHomepage(models.Model):
    _name = 'ref.footer.homepage.data'
    _description = 'Footer'
    
    text= fields.Char(string='Text')   
    link = fields.Char(string='Link')
    footer_ids = fields.Many2one('ref.homepage.footer', string='Footer') 



class BlogHeading(models.Model):
    _name = 'blog.heading'
    _description = 'Blog Heading'

    name = fields.Char(string="Blog Title")
    is_active = fields.Boolean('Active', default = True)
    section =fields.One2many('blog.subheading', 'heading_id', string='Section')

 
class BlogSubheading(models.Model):
    _name = 'blog.subheading'
    _description = 'Blog Subheading'
    _rec_name = "slug"

    name = fields.Char(string="Subheading")  
    slug = fields.Char(string="Slug", compute="_compute_slug", store=True)   
    date = fields.Char(string="Date")  
    image = fields.Binary(string="Image") 
    categories = fields.Many2one('service.service', string="Categories")
    description = fields.Char(string="Description")
    heading_id = fields.Many2one('blog.heading', string="Blog Heading", ondelete="cascade")  

    
            
    @api.depends('name')
    def _compute_slug(self):
        for record in self:
            if record.name:
                record.slug = re.sub(r'[\W_]+', '-', record.name.lower()).strip('-')




# class HomeMenu(models.Model):
#     _name = 'home.menu'
#     _description = 'Home Menu'

#     name = fields.Char(string='Menu Name', required=True)
#     description = fields.Text(string='Description')
#     submenu_ids = fields.One2many('home.submenu', 'menu_id', string='Submenus')
    
    
# class HomeSubMenu(models.Model):
#     _name = 'home.submenu'
#     _description = 'Home Submenu'

#     name = fields.Char(string='Submenu Name', required=True)
#     slug = fields.Char(string="Slug", compute="_compute_slug", store=True)  
#     link = fields.Char(string='Link')
#     description = fields.Text(string='Description')
#     image = fields.Binary(string='Image')   
#     menu_id = fields.Many2one('home.menu', string='Menu', required=True)
    
    
#     @api.depends('name')
#     def _compute_slug(self):
#         for record in self:
#             if record.name:
#                 record.slug = re.sub(r'[\W_]+', '-', record.name.lower()).strip('-')