/* The head's check of a command from outside, as ../PROTOCOL.md §6 and ../../mayak/FIRMWARE.md §8
 * fix it: `WINDOW`, `COMMAND` (the handset's JSON command, the server's alike), `IMAGE` (a piece of
 * a board's program) and `SET_K1`, each `type 1 B · counter 4 B · body · tag 8 B`. The counter must
 * be above the stored one — checked first, so a replay costs no MAC — and the tag is HMAC-SHA-256
 * over the station's 3 B and every byte of the message before the tag, under the work key, or under
 * K0 alone for `SET_K1`, its first 8 B. The work key is derived from K0‖K1; a handset holds it and
 * neither of the two. A `COMMAND` under counter 0 is a read, taken unchecked. `SET_K1`'s new key
 * comes wrapped: XOR'd with the first 8 B of HMAC-SHA-256 under K0 over the station and the counter.
 * The SHA is the head's engine; here it is the archive's reference (../archive/ref/c/session.c). */
#ifndef NIC_CMD_H
#define NIC_CMD_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t k0[8], k1[8];
    uint32_t station;          /* the 3 B identity */
    uint32_t counter;          /* the stored one: the last command accepted */
    uint32_t stale, forged;    /* dropped, for the event log */
} nic_cmd_keys;

#define NIC_CMD_MAX 1024u      /* a command's bytes before its tag */
#define NIC_IMAGE_HEAD 11u     /* an IMAGE's before its piece: type, counter, bus, address, offset */
#define NIC_IMAGE_PIECE 16384u /* and the piece's, at most */

enum nic_cmd_result { NIC_CMD_OK = 0, NIC_CMD_SIZE, NIC_CMD_STALE, NIC_CMD_FORGED,
                      NIC_CMD_READ,     /* a COMMAND under counter 0: a refresh, nothing moved */
                      NIC_CMD_TYPE };   /* no command of this session */

enum { NIC_MSG_WINDOW = 6, NIC_MSG_COMMAND = 8, NIC_MSG_SET_K1 = 9, NIC_MSG_IMAGE = 10 };

/* The message without its COBS framing. On OK the counter is taken: the caller persists it
 * before it acts on the command, so a reboot cannot open a replay. */
enum nic_cmd_result nic_cmd_check(nic_cmd_keys *s, const uint8_t *msg, size_t n, int k0_alone);
/* The work key: the first 16 B of HMAC-SHA-256 under K0‖K1 over the station's 3 B. The server
 * works it out for a handset, the head for itself. */
void nic_cmd_work(const uint8_t k0[8], const uint8_t k1[8], uint32_t station, uint8_t work[16]);
/* The server's or the handset's side: the tag written behind the message's first n bytes, under
 * the work key's 16 B, or K0's 8 B for `SET_K1`. */
void nic_cmd_sign(const uint8_t *key, size_t klen, uint32_t station, uint8_t *msg, size_t n);
/* SET K1 accepted: the new K1, and with it a new work key. */
void nic_cmd_rekey(nic_cmd_keys *s, const uint8_t k1[8]);
/* The wrap for a counter: XOR'd with K1 both ways. */
void nic_cmd_pad(const nic_cmd_keys *s, uint32_t counter, uint8_t pad[8]);
/* A Njord unit's key as the handset's `fieldkey` brings it: nonce 8 B · the key XOR'd with the first
 * 16 B of HMAC-SHA-256 under K0 over the station, the Iris's ModBus address, the unit's number and
 * the nonce · tag 8 B, the same over the wrapped key too. 0 with the key, -1 when the tag fails:
 * another station's, Iris's or unit's, or changed on the way. */
#define NIC_FIELD_KEY 32u
int nic_cmd_field_key(const nic_cmd_keys *s, uint8_t iris, uint8_t unit, const uint8_t k[NIC_FIELD_KEY],
                      uint8_t key[16]);
/* A message as the uplink or the handset delivers it, unframed: checked by its type, a SET_K1's
 * new key unwrapped and taken. */
enum nic_cmd_result nic_cmd_take(nic_cmd_keys *s, const uint8_t *msg, size_t n);

#endif
