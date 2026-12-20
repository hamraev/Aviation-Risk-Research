"""Parse actual HTML form names/options without inventing server parameters."""
from html.parser import HTMLParser


class FormParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields={}; self.checkboxes={}; self.options={}; self.actions=[]
        self.select=None; self.option=None
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='form':self.actions.append(d.get('action',''))
        elif tag=='input' and d.get('name'):
            name=d['name']; kind=d.get('type','text').lower()
            if kind=='checkbox':self.checkboxes[name]=d.get('value','on')
            if kind in ['checkbox','radio'] and 'checked' not in d:return
            if kind in ['button','submit','image','reset','file']:return
            self.fields[name]=d.get('value','')
        elif tag=='select':
            self.select=d.get('name');self.options.setdefault(self.select,[])
        elif tag=='option' and self.select:
            self.option=(d.get('value'), 'selected' in d)
    def handle_data(self,data):
        if self.select and self.option:
            value,selected=self.option
            value=value if value is not None else data.strip()
            self.options[self.select].append(value)
            if selected or self.select not in self.fields:self.fields[self.select]=value
            self.option=None
    def handle_endtag(self,tag):
        if tag=='select':self.select=None
        elif tag=='option':self.option=None
