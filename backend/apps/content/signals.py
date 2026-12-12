import json
import logging

from django.conf import settings
from django.db import transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from pywebpush import WebPushException, webpush

from .models import Article, PushSubscription

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=Article)
def remember_previous_publication_state(sender, instance, **kwargs):
    if not instance.pk:
        instance._should_notify_subscribers = bool(instance.is_published)
        return
    was_published = (
        sender.objects.filter(pk=instance.pk)
        .values_list("is_published", flat=True)
        .first()
    )
    instance._should_notify_subscribers = bool(instance.is_published and not was_published)


def dispatch_article_notification(article_id):
    private_key = getattr(settings, "VAPID_PRIVATE_KEY", None)
    claims_email = getattr(settings, "VAPID_CLAIMS_EMAIL", None)
    if not private_key or not claims_email:
        logger.warning("Push notifications skipped: VAPID credentials are not configured.")
        return

    article = Article.objects.filter(pk=article_id, is_published=True).first()
    if not article:
        return

    payload = {
        "title": "Nouvel article — Maison Grâce Divine",
        "body": article.title,
        "url": f"/blog/{article.slug}",
        "icon": "/icon-192.png",
    }

    for subscription in PushSubscription.objects.all().iterator():
        try:
            webpush(
                subscription_info={
                    "endpoint": subscription.endpoint,
                    "keys": {
                        "p256dh": subscription.p256dh,
                        "auth": subscription.auth,
                    },
                },
                data=json.dumps(payload),
                vapid_private_key=private_key,
                vapid_claims={"sub": claims_email},
            )
        except WebPushException as exc:
            response = getattr(exc, "response", None)
            if response is not None and response.status_code in (404, 410):
                subscription.delete()
            else:
                logger.exception("Push delivery failed for subscription %s", subscription.pk)
        except Exception:
            # Une panne du fournisseur push ne doit jamais annuler la publication.
            logger.exception("Unexpected push notification failure.")


@receiver(post_save, sender=Article)
def notify_subscribers_on_publish(sender, instance, **kwargs):
    if getattr(instance, "_should_notify_subscribers", False):
        transaction.on_commit(
            lambda article_id=instance.pk: dispatch_article_notification(article_id)
        )
