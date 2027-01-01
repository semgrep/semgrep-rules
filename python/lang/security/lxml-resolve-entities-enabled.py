from lxml import etree
import lxml.etree


def bad_xmlparser(untrusted_xml: bytes):
    # ruleid: lxml-resolve-entities-enabled
    parser = etree.XMLParser(resolve_entities=True)
    return etree.fromstring(untrusted_xml, parser)


def bad_qualified(untrusted_xml: bytes):
    # ruleid: lxml-resolve-entities-enabled
    parser = lxml.etree.XMLParser(encoding="utf-8", resolve_entities=True, no_network=False)
    return etree.fromstring(untrusted_xml, parser)


def bad_pull_parser():
    # ruleid: lxml-resolve-entities-enabled
    return etree.XMLPullParser(resolve_entities=True)


def bad_etcompat_parser():
    # ruleid: lxml-resolve-entities-enabled
    return etree.ETCompatXMLParser(resolve_entities=True)


def ok_false(untrusted_xml: bytes):
    # ok: lxml-resolve-entities-enabled
    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    return etree.fromstring(untrusted_xml, parser)


def ok_internal():
    # ok: lxml-resolve-entities-enabled
    return etree.XMLParser(resolve_entities="internal")


def ok_default():
    # ok: lxml-resolve-entities-enabled
    return etree.XMLParser()


def ok_other_callable():
    # ok: lxml-resolve-entities-enabled
    return etree.parse("trusted.xml", etree.HTMLParser(resolve_entities=True))
