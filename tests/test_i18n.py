"""Unit tests for the i18n module."""

import i18n


class TestGetTranslations:
    """Tests for get_translations()."""

    def test_english_translations_complete(self):
        t = i18n.get_translations('en')
        assert isinstance(t, dict)
        assert len(t) > 0
        assert t['site_title'] == 'Movie Recommender'

    def test_spanish_translations_complete(self):
        t = i18n.get_translations('es')
        assert isinstance(t, dict)
        assert len(t) > 0
        assert t['site_title'] == 'Recomendador de Peliculas'

    def test_german_translations_complete(self):
        t = i18n.get_translations('de')
        assert isinstance(t, dict)
        assert len(t) > 0
        assert t['site_title'] == 'Filmempfehlung'

    def test_fallback_to_english_for_unknown_code(self):
        t = i18n.get_translations('xx')
        en = i18n.get_translations('en')
        assert t == en

    def test_fallback_to_english_for_empty_string(self):
        t = i18n.get_translations('')
        en = i18n.get_translations('en')
        assert t == en

    def test_all_languages_have_identical_keys(self):
        en_keys = set(i18n.get_translations('en').keys())
        es_keys = set(i18n.get_translations('es').keys())
        de_keys = set(i18n.get_translations('de').keys())
        assert en_keys == es_keys, f"Missing in es: {en_keys - es_keys}, extra in es: {es_keys - en_keys}"
        assert en_keys == de_keys, f"Missing in de: {en_keys - de_keys}, extra in de: {de_keys - en_keys}"

    def test_translation_placeholders(self):
        t = i18n.get_translations('en')
        assert '{count}' in t['search_results']
        assert '{director}' in t['directed_by']
        assert '{query}' in t['error_no_results']


class TestGetLangFromParams:
    """Tests for get_lang_from_params()."""

    def test_english_param(self):
        assert i18n.get_lang_from_params({'lang': ['en']}) == 'en'

    def test_spanish_param(self):
        assert i18n.get_lang_from_params({'lang': ['es']}) == 'es'

    def test_german_param(self):
        assert i18n.get_lang_from_params({'lang': ['de']}) == 'de'

    def test_missing_param_defaults_to_english(self):
        assert i18n.get_lang_from_params({}) == 'en'

    def test_invalid_lang_defaults_to_english(self):
        assert i18n.get_lang_from_params({'lang': ['xx']}) == 'en'

    def test_empty_string_defaults_to_english(self):
        assert i18n.get_lang_from_params({'lang': ['']}) == 'en'

    def test_params_with_other_keys(self):
        params = {'query': ['Inception'], 'lang': ['de']}
        assert i18n.get_lang_from_params(params) == 'de'


class TestSupportedLanguages:
    """Tests for module constants."""

    def test_supported_languages_dict(self):
        assert 'en' in i18n.SUPPORTED_LANGUAGES
        assert 'es' in i18n.SUPPORTED_LANGUAGES
        assert 'de' in i18n.SUPPORTED_LANGUAGES

    def test_default_lang(self):
        assert i18n.DEFAULT_LANG == 'en'
