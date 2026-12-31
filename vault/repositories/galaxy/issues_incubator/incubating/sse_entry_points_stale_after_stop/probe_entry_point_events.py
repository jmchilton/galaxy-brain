import json
import time
from urllib.parse import urljoin

import pytest

from galaxy.model import InteractiveToolEntryPoint, Job
from galaxy_test.base.sse import parse_sse_events, SSELineListener
from galaxy_test.driver.integration_util import IntegrationTestCase

PORTS = {"8888": {"host": "host.invalid", "port": 12345, "protocol": "http"}}


class TestStopEvents(IntegrationTestCase):
    framework_tool_and_types = True

    @classmethod
    def handle_galaxy_config_kwds(cls, config):
        super().handle_galaxy_config_kwds(config)
        config["enable_celery_tasks"] = False
        config["enable_sse_updates"] = True
        config["interactivetools_enable"] = True

    def _make(self):
        s = self._app.model.context
        job = Job()
        job.user_id = self._user_id_for_api_key(self.galaxy_interactor.api_key)
        job.tool_id = "interactivetool_simple"
        job.state = Job.states.RUNNING
        s.add(job)
        s.flush()
        s.add(InteractiveToolEntryPoint(job=job, tool_port=8888, entry_url="/", name="x", label="x",
              requires_domain=True, requires_path_in_url=False, requires_path_in_header_named=None))
        s.commit()
        return job

    def _listed(self, job):
        jid = self._app.security.encode_id(job.id)
        return [e["active"] for e in self._get("entry_points?running=true").json() if e["job_id"] == jid], jid

    def _run(self, action):
        listener = SSELineListener(urljoin(self.url, "api/events/stream"), self.galaxy_interactor.api_key)
        listener.start()
        try:
            job = self._make()
            time.sleep(1.5)
            print("PROBE created:", self._names(listener))
            self._app.interactivetool_manager.configure_entry_points(job, PORTS)
            listener.wait_for_event("entry_point_update")
            time.sleep(1)
            print("PROBE configured:", self._names(listener), self._listed(job)[0])
            n = len(self._names(listener))
            action(job)
            time.sleep(4)
            print("PROBE after action:", self._names(listener)[n:], "listed:", self._listed(job)[0], "state", job.state)
        finally:
            listener.stop()

    def _names(self, listener):
        return [(e.get("event"), e.get("data")) for e in parse_sse_events("".join(listener._collected)) if e.get("event") in ("entry_point_update", "job_update")]

    def test_api_stop(self):
        def act(job):
            ep = [e for e in self._get("entry_points?running=true").json() if e["job_id"] == self._listed(job)[1]][0]
            self._delete(f"entry_points/{ep['id']}").raise_for_status()
        self._run(act)

    def test_job_end_order(self):
        # what InteractiveTool.exec_after_process does, then what JobWrapper.finish does after it
        def act(job):
            m = self._app.interactivetool_manager
            m.remove_entry_points(job.interactivetool_entry_points)
            print("PROBE listed between remove_entry_points and final state:", self._listed(job)[0])
            job.set_state(Job.states.OK)
            self._app.model.context.commit()
        self._run(act)
