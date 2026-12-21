import logging


class OneLineFormatter(logging.Formatter):
    def format(self, record):
        result = super(OneLineFormatter, self).format(record)
        return result.replace("\n", "\\n")


def init_logger_with_one_line_formatter(logger):
    for handler in logger.handlers:
        if handler.formatter:
            fmt = handler.formatter._fmt

            if fmt:
                fmt = fmt.replace(" %(levelname)s", " [%(levelname)s]")

            handler.formatter = OneLineFormatter(fmt, handler.formatter.datefmt)
        else:
            handler.formatter = OneLineFormatter()
