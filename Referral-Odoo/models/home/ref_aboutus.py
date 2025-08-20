from odoo import models, fields, api
from odoo.exceptions import ValidationError

class About(models.Model):
    _name = 'ref.aboutus'
    _description = 'Banner'
    _rec_name ='title'

    title = fields.Char(string='Title')
    heading = fields.Char(string='Heading')
    description = fields.Text(string='Description')
    banner_image = fields.Binary(string='Banner Image')
    button_text = fields.Char(string='button_text')  
    button_link = fields.Char(string='button_link')

    banner_image_alt_text = fields.Char(string='Banner Image Alt Text')


class AboutUsContentRef(models.Model):
    _name = 'ref.aboutus_content'
    _description = 'content'
    _rec_name ='heading'

    label = fields.Char(string='Label', required=True)
    heading = fields.Char(string='Heading', required=True)
    description = fields.Text(string='Description')
    button_text = fields.Char(string='Button Text')
    button_link = fields.Char(string='Button Link')
    icon_image_alt_text = fields.Char(string='Icon Image Alt Text')
    icon_image = fields.Binary(string='Icon Image')
    contact_heading = fields.Char(string='Contact Heading')
    contact_number = fields.Char(string='Contact Number',required=True)
    content_ids = fields.One2many('ref.aboutus_multicontent', 'sections_id', string='Content_Id')
    muti_content_id = fields.One2many('ref.aboutus_multicontent_field', 'section_id', string='MultiContent_Id')


class AboutUsMultiContent(models.Model):
    _name = 'ref.aboutus_multicontent'
    _description = 'multicontent'
    
    sections_id = fields.Many2one("ref.aboutus_content", required=True, string="Section", ondelete='cascade')
    image = fields.Binary(string='Image')
    alt_text = fields.Char(string=' Img Alt Text')

    # @api.model
    # def create(self, vals):
    #     record_count = self.search_count([])
    #     if record_count >= 2:
    #         raise ValidationError("You can only create a maximum of two records in content_id table.")
    #     return super(AboutUsMultiContent, self).create(vals)


    # def write(self, vals):
    #     if len(self) > 2:
    #         raise ValidationError("You can only have two records in content_id table.")
    #     return super(AboutUsMultiContent, self).write(vals)

            


class AboutUsMultiContents(models.Model):
    _name = 'ref.aboutus_multicontent_field'
    _description = ' aboutus multicontent'
    
    section_id = fields.Many2one("ref.aboutus_content", required=True, string="Sections", ondelete='cascade')
    heading = fields.Char(string='Heading')
    description = fields.Char(string='Description')
    image = fields.Binary(string="Image") 
    alt_text =  fields.Char(string='Alternative text')  
    value = fields.Char(string='Value')
    text = fields.Text(string='Text')    


class AboutUsFeatures(models.Model):  
        _name = 'ref.aboutus_features'
        _description = ' aboutus features'
        _rec_name ='heading' 
        
        title= fields.Char(string='Title') 
        label = fields.Char(string='Label' ) 
        heading = fields.Char(string='Heading')
        content_ids = fields.One2many('ref.aboutus_features_content', 'section_id', string='Content')

class AboutUsFeaturesContent(models.Model):  
        _name = 'ref.aboutus_features_content'
        _description = ' aboutus features' 

        cart_num = fields.Integer(string='Cart Num' )
        label = fields.Char(string='Label',) 
        heading = fields.Char(string='Heading')  
        description = fields.Html(string='Description')  
        image = fields.Binary(string='Image') 
        section_id = fields.Many2one("ref.aboutus_features", required=True, string="Section", ondelete='cascade')   


class AboutUsContent(models.Model):  
        _name = 'ref.aboutus_services'
        _description = ' aboutus service section' 
        _rec_name ='heading' 
        
        title = fields.Char(string='Title')
        heading = fields.Char(string='Heading')  
        description = fields.Text(string='Description')
        image = fields.Binary(string='Image') 
        button_text = fields.Char(string='Button Text')
        button_link = fields.Char(string='Button Link') 



class AboutUsRepeater(models.Model):  
        _name = 'ref.aboutus_repeat_main'
        _description = ' aboutus service section' 
        _rec_name ='title' 

        title = fields.Char(string='Title')
         
        content_ids = fields.One2many('ref.aboutus_repeat', 'section_id', string='Content')

class AboutUsRepeat(models.Model):  
        _name = 'ref.aboutus_repeat'
        _description = ' aboutus service section' 
        _rec_name ='heading' 

        image = fields.Binary(string='Image') 
        alt_text = fields.Char(string=' Img Alt Text')
        heading = fields.Char(string='Heading')  
        description =  fields.Html(translate=True)  
        section_id = fields.Many2one("ref.aboutus_repeat_main", required=True, string="Section", ondelete='cascade')      




class Faq_About_us(models.Model):
    _name = 'ref.faq.aboutus'
    _description = 'FAQ About Us'

    heading = fields.Char(string='Heading')
    faq_lines = fields.One2many('ref.aboutus.faq', 'faq_id', string='FAQ Lines')

class Ref_FaqAbout_us(models.Model):
    _name = 'ref.aboutus.faq'
    _description = 'About Us FAQ  '

    question = fields.Char(string='Question')
    answer = fields.Text(string='Answer')
    faq_id = fields.Many2one('ref.faq.aboutus', string='FAQ')
