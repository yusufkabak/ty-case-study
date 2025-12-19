import logging
import uuid
from confluent_kafka.admin import AdminClient, NewTopic, ConfigResource, ConfigEntry
from confluent_kafka import Consumer, KafkaException, TopicPartition

log = logging.getLogger("app.kafka")

class KafkaFacade:
    def __init__(self, conf: dict, admin_timeout_s: int = 10):
        self._conf = conf
        self._admin_timeout_s = admin_timeout_s
        self._admin = AdminClient(conf)
        log.info("KafkaFacade initialized with bootstrap_servers=%s", conf.get("bootstrap.servers"))

    def list_brokers(self) -> list[dict]:
        log.debug("Listing brokers")
        md = self._admin.list_topics(timeout=self._admin_timeout_s)
        brokers = []
        for _, b in md.brokers.items():
            brokers.append({
                "id": b.id,
                "host": b.host,
                "port": b.port,
            })
        log.info("Found %d brokers", len(brokers))
        return sorted(brokers, key=lambda x: x["id"])

    def list_topics(self) -> list[dict]:
        log.debug("Listing topics")
        md = self._admin.list_topics(timeout=self._admin_timeout_s)
        out = []
        for name, t in md.topics.items():
            if t.error is not None:
                log.warning("Error listing topic %s: %s", name, t.error)
                continue
            partitions = list(t.partitions.values())
            rf = 0
            if partitions:
                rf = len(partitions[0].replicas)
            out.append({
                "name": name,
                "partition_count": len(partitions),
                "replication_factor": rf,
            })
        log.info("Found %d topics", len(out))
        return sorted(out, key=lambda x: x["name"])

    def create_topics(self, topics: list[dict]) -> dict:
        log.info("Creating %d topics", len(topics))
        new_topics = []
        for t in topics:
            new_topics.append(NewTopic(
                topic=t["name"],
                num_partitions=t["partitions"],
                replication_factor=t["replication_factor"],
                config=t.get("configs") or {}
            ))
        fs = self._admin.create_topics(new_topics, request_timeout=self._admin_timeout_s)
        results = {}
        for name, f in fs.items():
            try:
                f.result(self._admin_timeout_s)
                results[name] = {"status": "created"}
                log.info("Topic %s created", name)
            except Exception as e:
                # topic exists vb.
                results[name] = {"status": "failed", "error": str(e)}
                log.error("Failed to create topic %s: %s", name, e)
        return results

    def describe_topic(self, topic_name: str) -> dict:
        log.debug("Describing topic %s", topic_name)
        md = self._admin.list_topics(topic=topic_name, timeout=self._admin_timeout_s)
        t = md.topics.get(topic_name)
        if not t or t.error is not None:
            log.warning("Topic %s not found or error", topic_name)
            raise KeyError(topic_name)

        # partitions
        partitions = []
        for pid, p in t.partitions.items():
            partitions.append({
                "partition_id": pid,
                "leader": p.leader,
                "replicas": list(p.replicas),
                "isr": list(p.isrs),
            })

        # topic configs
        cr = ConfigResource(ConfigResource.Type.TOPIC, topic_name)
        cfg_fut = self._admin.describe_configs([cr])
        cfg = {}
        try:
            res = cfg_fut[cr].result(self._admin_timeout_s)
            for k, v in res.items():
                cfg[k] = v.value
        except Exception as e:
            cfg = {"_error": str(e)}

        rf = 0
        if partitions:
            rf = len(partitions[0]["replicas"])

        return {
            "name": topic_name,
            "partition_count": len(partitions),
            "replication_factor": rf,
            "partitions": sorted(partitions, key=lambda x: x["partition_id"]),
            "configs": cfg,
        }

    def alter_topic_configs(self, topic_name: str, configs: dict[str, str]) -> dict:
        log.info("Altering configs for topic %s: %s", topic_name, configs)
        cr = ConfigResource(ConfigResource.Type.TOPIC, topic_name)
        # Incremental alter is safer for partial updates
        entries = [ConfigEntry(k, v) for k, v in configs.items()]
        fs = self._admin.incremental_alter_configs({cr: entries})
        try:
            fs[cr].result(self._admin_timeout_s)
            log.info("Successfully altered configs for topic %s", topic_name)
            return {"status": "updated", "topic": topic_name, "updated_configs": configs}
        except Exception as e:
            log.error("Failed to alter configs for topic %s: %s", topic_name, e)
            return {"status": "failed", "topic": topic_name, "error": str(e)}

    def list_consumer_groups(self) -> list[dict]:
        log.debug("Listing consumer groups")
        groups = self._admin.list_groups(timeout=self._admin_timeout_s)
        out = []
        for g in groups:
            out.append({"group_id": g.id, "state": g.state, "protocol_type": g.protocol_type})
        log.info("Found %d consumer groups", len(out))
        return sorted(out, key=lambda x: x["group_id"])

    def consumer_group_details(self, group_id: str) -> dict:
        log.debug("Fetching details for consumer group %s", group_id)
        # Describe group
        dg = self._admin.describe_consumer_groups([group_id])
        desc = dg[group_id].result(self._admin_timeout_s)

        # Offsets
        offsets = self._admin.list_consumer_group_offsets(group_id)
        cgo = offsets.result(self._admin_timeout_s)  # dict[TopicPartition, OffsetAndMetadata]

        # For lag: need log-end offsets per partition (use a lightweight Consumer)
        consumer = Consumer(self._consumer_conf(group_id=f"mgmt-api-lag-{uuid.uuid4()}"))
        try:
            partitions = []
            for tp, om in cgo.items():
                committed = om.offset
                # committed can be -1001 / None for unset
                low, high = consumer.get_watermark_offsets(TopicPartition(tp.topic, tp.partition), timeout=self._admin_timeout_s)
                lag = None
                if committed is not None and committed >= 0:
                    lag = max(high - committed, 0)
                partitions.append({
                    "topic": tp.topic,
                    "partition": tp.partition,
                    "current_offset": committed,
                    "log_end_offset": high,
                    "lag": lag,
                })
        finally:
            consumer.close()

        members = []
        for m in desc.members:
            members.append({
                "member_id": m.member_id,
                "client_id": m.client_id,
                "host": m.host,
            })

        coordinator = None
        if desc.coordinator:
            coordinator = {"id": desc.coordinator.id, "host": desc.coordinator.host, "port": desc.coordinator.port}

        return {
            "group_id": desc.group_id,
            "state": desc.state,
            "protocol_type": desc.protocol_type,
            "coordinator": coordinator,
            "members": members,
            "assignments_and_offsets": sorted(partitions, key=lambda x: (x["topic"], x["partition"])),
        }

    def _consumer_conf(self, group_id: str) -> dict:
        # Consumer lag calculation needs same security settings
        conf = dict(self._conf)
        conf.update({
            "group.id": group_id,
            "enable.auto.commit": False,
            "auto.offset.reset": "latest",
        })
        return conf
