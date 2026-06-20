import time


class SnowFlake:
    def __init__(self, worker_id, datacenter_id, sequence=0):
        self.worker_id = worker_id
        self.datacenter_id = datacenter_id
        self.sequence = sequence
        self.tw_epoch = 1288834974657
        self.worker_id_bits = 5
        self.datacenter_id_bits = 5
        self.max_worker_id = -1 ^ (-1 << self.worker_id_bits)
        self.max_datacenter_id = -1 ^ (-1 << self.datacenter_id_bits)
        self.sequence_bits = 12
        self.sequence_mask = -1 ^ (-1 << self.sequence_bits)
        self.last_timestamp = self.current_timestamp()

        if self.worker_id > self.max_worker_id or self.worker_id < 0:
            raise ValueError(f"Worker ID must be between 0 and {self.max_worker_id}")
        if self.datacenter_id > self.max_datacenter_id or self.datacenter_id < 0:
            raise ValueError(
                f"Datacenter ID must be between 0 and {self.max_datacenter_id}"
            )

    @staticmethod
    def current_timestamp():
        return int(time.time() * 1000)

    def generate(self):
        timestamp = self.current_timestamp()

        if timestamp < self.last_timestamp:
            raise ValueError(
                "Clock moved backwards."
                " Refusing to generate ID for {} milliseconds".format(
                    self.last_timestamp - timestamp
                )
            )

        if timestamp == self.last_timestamp:
            self.sequence = (self.sequence + 1) & self.sequence_mask
            if self.sequence == 0:
                timestamp = self.wait_next_millis(self.last_timestamp)
        else:
            self.sequence = 0

        self.last_timestamp = timestamp
        generated_id = (
            ((timestamp - self.tw_epoch) << (self.worker_id_bits + self.datacenter_id_bits))
            | (self.datacenter_id << self.worker_id_bits)
            | self.worker_id << self.sequence_bits
            | self.sequence
        )
        return f"{generated_id:016d}"

    def wait_next_millis(self, last_timestamp):
        timestamp = self.current_timestamp()
        while timestamp <= last_timestamp:
            timestamp = self.current_timestamp()
        return timestamp


_snowflake_instance = SnowFlake(worker_id=1, datacenter_id=1)


def generate():
    return _snowflake_instance.generate()
