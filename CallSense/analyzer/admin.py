from django.contrib import admin

# Register your models here.
from analyzer.models import AudioFile

class analyzerinfo(admin.ModelAdmin):
    list_display=('file','uploaded_at')

admin.site.register(AudioFile,analyzerinfo)