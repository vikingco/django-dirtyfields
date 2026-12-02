from datetime import timedelta

import pytest
from django.test.utils import override_settings

from .models import DefaultDirtyFieldsModelTest


@pytest.mark.django_db
def test_save_only_writes_dirty_fields():
    first_copy = DefaultDirtyFieldsModelTest.objects.create(characters="dummy")
    second_copy = DefaultDirtyFieldsModelTest.objects.get(pk=first_copy.pk)

    first_copy.characters = "changed"
    first_copy.save()
    second_copy.boolean = False
    second_copy.save()

    saved = DefaultDirtyFieldsModelTest.objects.get(pk=first_copy.pk)
    assert saved.characters == "changed"
    assert saved.boolean is False


@pytest.mark.django_db
def test_save_with_update_fields_only_writes_those_fields():
    instance = DefaultDirtyFieldsModelTest.objects.create(characters="dummy")

    instance.characters = "changed"
    instance.boolean = False
    instance.save(update_fields=["boolean"])

    saved = DefaultDirtyFieldsModelTest.objects.get(pk=instance.pk)
    assert saved.characters == "dummy"
    assert saved.boolean is False


@pytest.mark.django_db
def test_save_with_force_insert_inserts_a_new_row():
    original = DefaultDirtyFieldsModelTest.objects.create(characters="dummy")
    copy = DefaultDirtyFieldsModelTest.objects.get(pk=original.pk)

    copy.pk = original.pk + 1
    copy.characters = "copy"
    copy.save(force_insert=True)

    assert DefaultDirtyFieldsModelTest.objects.get(pk=original.pk).characters == "dummy"
    assert DefaultDirtyFieldsModelTest.objects.get(pk=copy.pk).characters == "copy"


@pytest.mark.django_db
@override_settings(DIRTYFIELDS_UPDATE_AUTO_NOW=True)
def test_save_updates_auto_now_field_when_setting_is_on():
    created = DefaultDirtyFieldsModelTest.objects.create(characters="dummy")
    an_hour_ago = created.updated_at - timedelta(hours=1)
    DefaultDirtyFieldsModelTest.objects.filter(pk=created.pk).update(updated_at=an_hour_ago)
    instance = DefaultDirtyFieldsModelTest.objects.get(pk=created.pk)

    instance.characters = "changed"
    instance.save()

    saved = DefaultDirtyFieldsModelTest.objects.get(pk=created.pk)
    assert saved.characters == "changed"
    assert saved.updated_at > an_hour_ago


@pytest.mark.django_db
def test_save_all_writes_every_field():
    first_copy = DefaultDirtyFieldsModelTest.objects.create(characters="dummy")
    second_copy = DefaultDirtyFieldsModelTest.objects.get(pk=first_copy.pk)

    first_copy.characters = "changed"
    first_copy.save()
    second_copy.boolean = False
    second_copy.save(save_all=True)

    saved = DefaultDirtyFieldsModelTest.objects.get(pk=first_copy.pk)
    assert saved.characters == "dummy"
    assert saved.boolean is False
