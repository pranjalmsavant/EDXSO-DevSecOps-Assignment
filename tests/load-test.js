import http from 'k6/http';
import { check } from 'k6';

export const options = {
    scenarios: {
        generate: {
            executor: 'per-vu-iterations',
            vus: 50,
            iterations: 1,
            maxDuration: '2m',
        },
    },
    thresholds: {
        http_req_failed: ['rate<0.01'],
        http_req_duration: ['p(95)<2000'],
        checks: ['rate>0.99'],
    },
};

export default function () {
    const response = http.post(
        'http://api:8000/api/generate',
        JSON.stringify({
            title: __ENV.TEST_RUN + '-' + __VU
        }),
        {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + __ENV.DEMO_TOKEN,
                'Idempotency-Key': __ENV.TEST_RUN + '-' + __VU
            },
        }
    );

    check(response, {
        'job accepted': (r) => r.status === 202,
    });
}
