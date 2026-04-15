# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class File(models.Model):
    pk_file = models.BigIntegerField(primary_key=True)
    title = models.CharField(max_length=45)
    url = models.CharField(max_length=45)

    class Meta:
        managed = False
        db_table = 'file'


class User(models.Model):
    pk_user = models.AutoField(primary_key=True)
    username = models.CharField(max_length=45)
    email = models.CharField(max_length=45)
    password = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'user'


class UserHasFile(models.Model):
    pk = models.CompositePrimaryKey('fk_user', 'fk_file')
    fk_user = models.ForeignKey(User, models.DO_NOTHING, db_column='fk_user')
    fk_file = models.ForeignKey(File, models.DO_NOTHING, db_column='fk_file')
    author = models.CharField(max_length=1)

    class Meta:
        managed = False
        db_table = 'user_has_file'
