"""A5. 매장 — keep.md A5 의 한 줄이 테스트 하나다.
영업 중 판단은 현재 시각을 읽는다. 모든 관찰은 시각을 고정한 채 한다(problem.md P4).
"""
import datetime

from django.core.exceptions import ValidationError

from bakerydemo.locations.models import LocationOperatingHours, LocationPage, LocationsIndexPage

from .support import (
    BakeryTestCase, add_child, block_sequence, frozen_clock, links_of, original_bug, page_by_slug, screen, soup_of,
    text_of,
)

# 2019-02-11 은 월요일이다
MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY = range(11, 18)
ALL_SLUGS = ['akranes', 'new-york', 'hofn', 'nohours', 'partial', 'reykjavik', 'wellington', 'london']


def _main(response):
    return soup_of(response).find('main')


class LocationTests(BakeryTestCase):
    expected_file = 'a5_locations'

    @classmethod
    def add_data(cls):
        # 영업시간이 하나도 없는 매장
        add_child('locations', LocationPage(
            title='Nohours', slug='nohours', address='Nowhere 1', lat_long='10.5, -20.25', introduction='No hours at all'))
        # 월요일에 여는 시각만 있고 닫는 시각이 없는 매장
        partial = add_child('locations', LocationPage(
            title='Partial', slug='partial', address='Halfway 2', lat_long='11.5,-21.25'))
        LocationOperatingHours.objects.create(
            location=partial, day='MON', opening_time=datetime.time(9, 0), closing_time=None, closed=False)

    def _is_open_matrix(self, moments):
        matrix = {}
        for label, (day, hour, minute, second) in moments.items():
            with frozen_clock(2019, 2, day, hour, minute, second):
                matrix[label] = {p.slug: p.is_open() for p in LocationPage.objects.order_by('slug')}
        return matrix

    def _status_line(self, slug):
        response = self.client.get('/locations/%s/' % slug)
        return text_of(_main(response).find('h1').find_next('p'))

    # --- A5-01
    def test_A5_01_list_is_ordered_by_title(self):
        response = self.client.get('/locations/')
        self.check('A5-01', {'hrefs': [href for text, href in links_of(_main(response)) if text and 'maps' not in href]})

    # --- A5-02
    def test_A5_02_card_image_title_address_and_map_button(self):
        self.check('A5-02', screen(self.client.get('/locations/')))

    # --- A5-03
    def test_A5_03_opening_hours_per_weekday_and_closed(self):
        observed = {}
        with frozen_clock(2019, 2, MONDAY, 10):
            for slug in ALL_SLUGS:
                main = _main(self.client.get('/locations/%s/' % slug))
                observed[slug] = {
                    'heading_shown': 'Opening hours' in text_of(main),
                    'hours': [text_of(t) for t in main.find_all('time')],
                }
        self.check('A5-03', observed)

    # --- A5-04
    def test_A5_04_status_text_is_one_of_two_phrases(self):
        observed = {}
        for label, (day, hour) in {'monday_10': (MONDAY, 10), 'monday_19': (MONDAY, 19), 'saturday_10': (SATURDAY, 10)}.items():
            with frozen_clock(2019, 2, day, hour):
                observed[label] = {slug: self._status_line(slug) for slug in ALL_SLUGS}
        observed['phrases'] = sorted({phrase for by_slug in observed.values() for phrase in by_slug.values()})
        self.check('A5-04', observed)

    # --- A5-05
    @original_bug('요일을 strftime("%a").upper() 로 만들어 TUE · THU 가 되는데 DB 요일 코드는 TUES · THUR 라서, 화요일과 목요일에는 영업시간이 있어도 항상 「closed」가 된다. 그대로 지킨다.')
    def test_A5_05_is_open_by_weekday_abbreviation_and_time(self):
        weekdays = {
            'mon_12:00': (MONDAY, 12, 0, 0), 'tue_12:00': (TUESDAY, 12, 0, 0), 'wed_12:00': (WEDNESDAY, 12, 0, 0),
            'thu_12:00': (THURSDAY, 12, 0, 0), 'fri_12:00': (FRIDAY, 12, 0, 0), 'sat_12:00': (SATURDAY, 12, 0, 0),
            'sun_12:00': (SUNDAY, 12, 0, 0),
        }
        boundaries = {
            'mon_07:59:59': (MONDAY, 7, 59, 59), 'mon_08:00:00': (MONDAY, 8, 0, 0), 'mon_09:00:00': (MONDAY, 9, 0, 0),
            'mon_17:59:59': (MONDAY, 17, 59, 59), 'mon_18:00:00': (MONDAY, 18, 0, 0), 'mon_18:00:01': (MONDAY, 18, 0, 1),
            'wed_06:00:00': (WEDNESDAY, 6, 0, 0), 'wed_05:59:59': (WEDNESDAY, 5, 59, 59),
        }
        shown = {}
        for label, (day, hour) in {'monday_10': (MONDAY, 10), 'tuesday_10': (TUESDAY, 10), 'thursday_10': (THURSDAY, 10)}.items():
            with frozen_clock(2019, 2, day, hour):
                shown[label] = self._status_line('new-york')
        self.check('A5-05', {
            'weekdays': self._is_open_matrix(weekdays),
            'boundaries': self._is_open_matrix(boundaries),
            'hof_status_line': shown,
        })

    # --- A5-06
    def test_A5_06_address_body_and_google_map(self):
        observed = {}
        with frozen_clock(2019, 2, MONDAY, 10):
            for slug in ('new-york', 'london', 'nohours'):
                response = self.client.get('/locations/%s/' % slug)
                soup = soup_of(response)
                main = soup.find('main')
                address = main.find('address')
                scripts = soup.find_all('script')
                inline = next((s.get_text() for s in scripts if 'initMap' in s.get_text()), '')
                observed[slug] = {
                    'address_lines': [line.strip() for line in address.get_text('\n').split('\n') if line.strip()],
                    'blocks': block_sequence(main),
                    'map_script_src': next((s.get('src') for s in scripts if 'maps.googleapis.com' in (s.get('src') or '')), None),
                    'map_center': [part.strip() for part in inline.split('center:')[1].split('zoom')[0].replace('{', ' ').replace('}', ' ').split(',')][:2] if 'center:' in inline else None,
                    'marker_title': inline.split("title: '")[1].split("'")[0] if "title: '" in inline else None,
                }
        self.check('A5-06', observed)

    # --- A5-07
    def test_A5_07_lat_long_format_is_validated(self):
        field = LocationPage._meta.get_field('lat_long')
        observed = {}
        for value in ['64.144018, -21.950953', '63.9095213,-16.7093877', '10,20', '-10.5,  -20.25', '10', '10,20,30',
                      'abc', '10, abc', '10.,20', '.5,20', '10;20', ' 10,20', '10,20 ', '']:
            try:
                field.run_validators(value)
                observed[repr(value)] = 'valid'
            except ValidationError as error:
                observed[repr(value)] = [error.messages, [e.code for e in error.error_list]]
        # 저장 전 검증(full_clean)에서도 막히는지
        page = LocationPage(title='Bad', slug='bad', address='x', lat_long='abc')
        try:
            page.full_clean()
            observed['full_clean_bad'] = 'valid'
        except ValidationError as error:
            observed['full_clean_bad'] = sorted(error.message_dict.keys())
        self.check('A5-07', observed)
