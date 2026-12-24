/* The head's command check; see nic_cmd.h. */
#include "nic_cmd.h"

#include <string.h>

#include "session.h"

static void station_3b(uint32_t station, uint8_t b[3])
{
    b[0] = (uint8_t)station;
    b[1] = (uint8_t)(station >> 8);
    b[2] = (uint8_t)(station >> 16);
}

void nic_cmd_work(const uint8_t k0[8], const uint8_t k1[8], uint32_t station, uint8_t work[16])
{
    uint8_t key[16], mac[32], st[3];
    memcpy(key, k0, 8);
    memcpy(key + 8, k1, 8);
    station_3b(station, st);
    ses_hmac_sha256(key, 16, st, 3, mac);
    memcpy(work, mac, 16);
}

static void tag_of(const uint8_t *key, size_t klen, uint32_t station, const uint8_t *msg, size_t n,
                   uint8_t t[8])
{
    uint8_t k[16] = {0}, st[3];          /* HMAC fills a short key with zeros: K0's 8 B alike */
    const uint8_t *parts[2] = {st, msg};
    size_t lens[2] = {3, n};
    memcpy(k, key, klen);
    station_3b(station, st);
    ses_tag(k, parts, lens, 2, t);
}

enum nic_cmd_result nic_cmd_check(nic_cmd_keys *s, const uint8_t *msg, size_t n, int k0_alone)
{
    if (n < 1 + 4 + 8 || n > (msg[0] == NIC_MSG_IMAGE ? NIC_IMAGE_HEAD + NIC_IMAGE_PIECE : NIC_CMD_MAX) + 8)
        return NIC_CMD_SIZE;
    uint32_t c = (uint32_t)msg[1] | (uint32_t)msg[2] << 8 | (uint32_t)msg[3] << 16
                 | (uint32_t)msg[4] << 24;
    if (c <= s->counter) {
        s->stale++;
        return NIC_CMD_STALE;
    }
    uint8_t work[16], t[8], d = 0;
    if (!k0_alone)
        nic_cmd_work(s->k0, s->k1, s->station, work);
    tag_of(k0_alone ? s->k0 : work, k0_alone ? 8 : 16, s->station, msg, n - 8, t);
    for (int i = 0; i < 8; i++)          /* compared in constant time */
        d |= (uint8_t)(t[i] ^ msg[n - 8 + i]);
    if (d) {
        s->forged++;
        return NIC_CMD_FORGED;
    }
    s->counter = c;
    return NIC_CMD_OK;
}

void nic_cmd_sign(const uint8_t *key, size_t klen, uint32_t station, uint8_t *msg, size_t n)
{
    tag_of(key, klen, station, msg, n, msg + n);
}

void nic_cmd_rekey(nic_cmd_keys *s, const uint8_t k1[8])
{
    memcpy(s->k1, k1, 8);
}

void nic_cmd_pad(const nic_cmd_keys *s, uint32_t counter, uint8_t pad[8])
{
    uint8_t d[7] = {(uint8_t)s->station, (uint8_t)(s->station >> 8), (uint8_t)(s->station >> 16),
                    (uint8_t)counter, (uint8_t)(counter >> 8), (uint8_t)(counter >> 16),
                    (uint8_t)(counter >> 24)}, mac[32];
    ses_hmac_sha256(s->k0, 8, d, 7, mac);
    memcpy(pad, mac, 8);
}

int nic_cmd_field_key(const nic_cmd_keys *s, uint8_t iris, uint8_t unit, const uint8_t k[NIC_FIELD_KEY],
                      uint8_t key[16])
{
    uint8_t d[5 + 24], mac[32], diff = 0;
    station_3b(s->station, d);
    d[3] = iris;
    d[4] = unit;
    memcpy(d + 5, k, 24);
    ses_hmac_sha256(s->k0, 8, d, sizeof d, mac);
    for (int i = 0; i < 8; i++)
        diff |= (uint8_t)(mac[i] ^ k[24 + i]);
    if (diff)
        return -1;
    ses_hmac_sha256(s->k0, 8, d, 5 + 8, mac);
    for (int i = 0; i < 16; i++)
        key[i] = (uint8_t)(k[8 + i] ^ mac[i]);
    return 0;
}

enum nic_cmd_result nic_cmd_take(nic_cmd_keys *s, const uint8_t *msg, size_t n)
{
    if (n < 1 + 4 + 8)
        return NIC_CMD_SIZE;
    switch (msg[0]) {
    case NIC_MSG_COMMAND:
        if ((msg[1] | msg[2] | msg[3] | msg[4]) == 0)
            return NIC_CMD_READ;
        return nic_cmd_check(s, msg, n, 0);
    case NIC_MSG_WINDOW:
        return n == 22 ? nic_cmd_check(s, msg, n, 0) : NIC_CMD_SIZE;
    case NIC_MSG_IMAGE:
        return n > NIC_IMAGE_HEAD + 8 ? nic_cmd_check(s, msg, n, 0) : NIC_CMD_SIZE;
    case NIC_MSG_SET_K1: {
        if (n != 21)
            return NIC_CMD_SIZE;
        enum nic_cmd_result r = nic_cmd_check(s, msg, n, 1);
        if (r != NIC_CMD_OK)
            return r;
        uint8_t pad[8], k1[8];
        nic_cmd_pad(s, s->counter, pad);
        for (int i = 0; i < 8; i++)
            k1[i] = (uint8_t)(msg[5 + i] ^ pad[i]);
        nic_cmd_rekey(s, k1);
        return NIC_CMD_OK;
    }
    default:
        return NIC_CMD_TYPE;
    }
}
