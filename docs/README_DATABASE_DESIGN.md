Project POC {
  database_type: "PostgreSQL"
}

/////////////////////////////////////////////////////////
// Enums
/////////////////////////////////////////////////////////
Enum user_role {
  admin
  resident
}

Enum priority_level {
  low
  medium
  high
}

Enum household_status {
  active        // Đang hoạt động/Đang ở
  vacant        // Trống/Không ở
}

/////////////////////////////////////////////////////////
// Users (gộp admin & cư dân)
/////////////////////////////////////////////////////////
Table users {
  user_id         int            [pk, increment]
  username        varchar(64)    [not null, unique, note: 'Tên đăng nhập duy nhất']
  password_hash   varchar(255)   [not null, note: 'Hash (bcrypt/argon2), không lưu mật khẩu thô']
  role            user_role      [not null, note: 'admin hoặc resident']
  household_id    int            [note: 'NULL với admin; resident trỏ tới households', ref: > households.household_id]
  created_at      timestamp      [not null, default: `now()`]
  updated_at      timestamp      [not null, default: `now()`]
}

/////////////////////////////////////////////////////////
// Households (Hộ dân)
/////////////////////////////////////////////////////////
Table households {
  household_id  int            [pk, increment]
  code          varchar(32)    [not null, unique, note: 'Mã hộ hiển thị, vd: A-01-01']
  building      varchar(8)     [not null, note: 'Tòa/Block, vd: A/B/C']
  floor         int            [not null]
  unit          varchar(8)     [not null, note: 'Số căn, vd: 01']
  head_name     varchar(128)   [not null, note: 'Chủ hộ']
  phone         varchar(32)    [not null]
  cccd          varchar(32)    [note: 'Tùy chọn']
  status        household_status [not null, default: 'active']
  note          text
  created_at    timestamp      [not null, default: `now()`]
  updated_at    timestamp      [not null, default: `now()`]

  Indexes {
    (building, floor, unit) [unique, name: 'uq_house_location']
  }
}

/////////////////////////////////////////////////////////
// Feedback (Phản hồi)
/////////////////////////////////////////////////////////
Table feedback_category {
  category_id   int           [pk, increment]
  name          varchar(64)   [not null, unique]
}

Table feedback_status {
  status_id     int           [pk, increment]
  name          varchar(32)   [not null, unique, note: 'Submitted/In-Progress/Resolved/Closed']
  description   varchar(255)
}

Table feedback {
  feedback_id          int             [pk, increment]
  household_id         int             [not null, ref: > households.household_id]
  title                varchar(200)    [not null]
  content              text
  category_id          int             [not null, ref: > feedback_category.category_id]
  status_id            int             [not null, ref: > feedback_status.status_id]
  priority             priority_level  [not null, default: 'medium']
  created_by_user_id   int             [not null, ref: > users.user_id, note: 'Tài khoản cư dân']
  assigned_admin_id    int             [ref: > users.user_id, note: 'Phân công xử lý (admin)']
  created_at           timestamp       [not null, default: `now()`]
  updated_at           timestamp       [not null, default: `now()`]

  Indexes {
    (household_id, created_at) [name: 'ix_feedback_house_created']
    (status_id, created_at)    [name: 'ix_feedback_status_created']
    (category_id)              [name: 'ix_feedback_category']
  }
}

Table feedback_attachment {
  attachment_id  int          [pk, increment]
  feedback_id    int          [not null, ref: > feedback.feedback_id]
  url            varchar(512) [not null, note: 'Đường dẫn tệp (MinIO/S3)']
  mime           varchar(100) [not null]
  size_bytes     int          [not null]
  created_at     timestamp    [not null, default: `now()`]
}

/////////////////////////////////////////////////////////
// Notices (Thông báo)
/////////////////////////////////////////////////////////
Table notice {
  notice_id            int           [pk, increment]
  title                varchar(200)  [not null]
  content              text          [not null]
  created_by_user_id   int           [not null, ref: > users.user_id, note: 'Admin tạo']
  created_at           timestamp     [not null, default: `now()`]
  updated_at           timestamp     [not null, default: `now()`]
}

Table notification_target {
  notice_id     int        [not null, ref: > notice.notice_id]
  household_id  int        [not null, ref: > households.household_id]
  delivered_at  timestamp
  read_at       timestamp

  Note: 'Bảng nối nhiều-nhiều giữa thông báo và hộ; theo dõi đã giao/đã đọc'
  Indexes {
    (notice_id, household_id) [pk, name: 'pk_notice_household']
  }
}

/////////////////////////////////////////////////////////
// Audit (Nhật ký thao tác cơ bản)
/////////////////////////////////////////////////////////
Table audit_log {
  audit_id       int          [pk, increment]
  actor_user_id  int          [not null, ref: > users.user_id]
  action         varchar(64)  [not null, note: 'vd: create_household, update_feedback_status']
  ref_table      varchar(64)  [not null, note: 'households/feedback/notice/...']
  ref_id         varchar(64)  [not null]
  diff           text
  at             timestamp    [not null, default: `now()`]

  Indexes {
    (actor_user_id, at)
    (ref_table, ref_id)
  }
}
