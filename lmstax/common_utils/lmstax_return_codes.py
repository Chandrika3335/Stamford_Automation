from enum import Enum, unique, auto

class SUCCESS_CODES (Enum):
    Created = 1
    Deleted = 2
    Valid   = 3
    Changed = 4
    Content = 5

class CLIENT_ERROR_CODES (Enum):
    Bad_Request                 = 0
    Unauthorized                = 1
    Bad_Option                  = 2
    Forbidden                   = 3
    Not_Found                   = 4
    Method_Not_Allowed          = 5
    Not_Acceptable              = 6
    Request_Entity_Incomplete   = 8
    Conflict                    = 9
    Precondition_Failed         = 12
    Request_Entity_Too_Large    = 13
    Unsupported_Content_Format  = 15

class SERVER_ERROR_CODES (Enum):
    Internal_Server_Error       = 0
    Not_Implemented             = 1
    Bad_Gateway                 = 2
    Service_Unavailable         = 3
    Gateway_Timeout             = 4
    Proxying_Not_Supported      = 5

class CLASS_CODES (Enum):
    SUCCESS_CODES                                   = 2
    CLIENT_ERROR_CODES                              = 4
    SERVER_ERROR_CODES                              = 5

class RETURN_CODES(Enum):
    SUCCESS_CREATED                                 = SUCCESS_CODES.Created.value
    SUCCESS_DELETED                                 = SUCCESS_CODES.Deleted.value
    SUCCESS_VALID                                   = SUCCESS_CODES.Valid.value
    SUCCESS_CHANGED                                 = SUCCESS_CODES.Changed.value
    SUCCESS_CONTENT                                 = SUCCESS_CODES.Content.value
    CLIENT_BAD_REQUEST                              = CLIENT_ERROR_CODES.Bad_Request.value
    CLIENT_UNAUTHORIZED                             = CLIENT_ERROR_CODES.Unauthorized.value
    CLIENT_BAD_OPTION                               = CLIENT_ERROR_CODES.Bad_Option.value
    CLIENT_FORBIDDEN                                = CLIENT_ERROR_CODES.Forbidden.value
    CLIENT_NOT_FOUND                                = CLIENT_ERROR_CODES.Not_Found.value
    CLIENT_METHOD_NOT_ALLOWED                       = CLIENT_ERROR_CODES.Method_Not_Allowed.value
    CLIENT_NOT_ACCEPTABLE                           = CLIENT_ERROR_CODES.Not_Acceptable.value
    CLIENT_REQUEST_ENTITTY_INCOMPLETE               = CLIENT_ERROR_CODES.Request_Entity_Incomplete.value
    CLIENT_CONFLICT                                 = CLIENT_ERROR_CODES.Conflict.value
    CLIENT_PRECONDITION_FAILED                      = CLIENT_ERROR_CODES.Precondition_Failed.value
    CLIENT_REQUEST_ENTITY_TOO_LARGE                 = CLIENT_ERROR_CODES.Request_Entity_Too_Large.value
    CLIENT_UNSUPPORTED_CONTENT_FORMAT               = CLIENT_ERROR_CODES.Unsupported_Content_Format.value
    SERVER_INTERNAL_SERVER_ERROR                    = SERVER_ERROR_CODES.Internal_Server_Error.value
    SERVER_NOT_IMPLEMENTED                          = SERVER_ERROR_CODES.Not_Implemented.value
    SERVER_BAD_GATEWAY                              = SERVER_ERROR_CODES.Bad_Gateway.value
    SERVER_SERVICE_UNAVAILABLE                      = SERVER_ERROR_CODES.Service_Unavailable.value
    SERVER_GATEWAY_TIMEOUT                          = SERVER_ERROR_CODES.Gateway_Timeout.value
    SERVER_PROXYING_NOT_SUPPORTED                   = SERVER_ERROR_CODES.Proxying_Not_Supported.value
    TEST_FAIL                                       = auto()
    TEST_PASS                                       = auto()
